"""A small Flask blog – the reference project for Module 16 of Python Lab for PPC.

Run (from this folder):
    flask --app blog init-db        # create the database with 3 sample posts
    flask --app blog run --debug    # open http://127.0.0.1:5000

Admin login: user "admin", password "change-me" – override with the environment
variables BLOG_ADMIN_USER and BLOG_ADMIN_PASSWORD_HASH (see README.md).
"""
from __future__ import annotations

import functools
import os
import re
import sqlite3
from datetime import datetime
from pathlib import Path

import markdown
from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from markupsafe import Markup
from werkzeug.security import check_password_hash, generate_password_hash

BASE = Path(__file__).resolve().parent

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("BLOG_SECRET_KEY", "dev-only-change-me"),
    DATABASE=str(BASE / "instance" / "blog.db"),
    ADMIN_USER=os.environ.get("BLOG_ADMIN_USER", "admin"),
    ADMIN_PASSWORD_HASH=os.environ.get("BLOG_ADMIN_PASSWORD_HASH") or generate_password_hash("change-me"),
)

SAMPLE_POSTS = [
    ("Never average a ratio",
     "A day with 10 impressions should not weigh as much as a day with 50,000.\n\n"
     "**Sum the components first, then divide.** That one rule fixes most broken PPC reports.",
     "reporting, pandas"),
    ("Search-term n-grams in ten lines",
     "Split every search term into words, add up cost and conversions per word, and sort.\n\n"
     "```python\nwords = terms.assign(word=terms['search_term'].str.split()).explode('word')\n```",
     "pandas, search terms"),
    ("How to spot a tracking break",
     "If **all** campaigns lose conversions on the same day while clicks stay normal, "
     "check the tag before you touch the bids.",
     "tracking, automation"),
]


# ------------------------------------------------------------------ database
def get_db() -> sqlite3.Connection:
    """One connection per request, stored on Flask's request-scoped `g` object."""
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(with_samples: bool = True) -> None:
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    db = get_db()
    db.executescript((BASE / "schema.sql").read_text(encoding="utf-8"))
    if with_samples:
        for title, body, tags in SAMPLE_POSTS:
            create_post(title, body, tags)


@app.cli.command("init-db")
def init_db_command() -> None:
    """flask --app blog init-db : (re)create the database with sample posts."""
    init_db()
    print("Initialised the database:", app.config["DATABASE"])


# ------------------------------------------------------------------ helpers
def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "post"


def unique_slug(title: str, exclude_id: int | None = None) -> str:
    base, n = slugify(title), 1
    slug = base
    while True:
        row = get_db().execute("SELECT id FROM posts WHERE slug = ?", (slug,)).fetchone()
        if row is None or row["id"] == exclude_id:
            return slug
        n += 1
        slug = f"{base}-{n}"


def clean_tags(text: str) -> str:
    tags = [t.strip().lower() for t in text.split(",") if t.strip()]
    return ", ".join(dict.fromkeys(tags))          # keep order, drop duplicates


def create_post(title: str, body: str, tags: str) -> str:
    slug = unique_slug(title)
    db = get_db()
    db.execute("INSERT INTO posts (slug, title, body, tags, created_at) VALUES (?, ?, ?, ?, ?)",
               (slug, title.strip(), body.strip(), clean_tags(tags), datetime.now().isoformat(timespec="minutes")))
    db.commit()
    return slug


def get_post(slug: str) -> sqlite3.Row:
    post = get_db().execute("SELECT * FROM posts WHERE slug = ?", (slug,)).fetchone()
    if post is None:
        abort(404)
    return post


def validate(form) -> list[str]:
    errors = []
    if not form.get("title", "").strip():
        errors.append("Title is required.")
    if len(form.get("title", "")) > 120:
        errors.append("Title is longer than 120 characters.")
    if not form.get("body", "").strip():
        errors.append("The post needs some text.")
    return errors


@app.template_filter("markdown")
def markdown_filter(text: str) -> Markup:
    # Only the admin writes posts, so we trust this HTML. Never render visitors' text like this.
    return Markup(markdown.markdown(text, extensions=["fenced_code", "tables"]))


@app.template_filter("tag_list")
def tag_list(text: str) -> list[str]:
    return [t.strip() for t in text.split(",") if t.strip()]


def login_required(view):
    """Decorator: send anonymous visitors to the login page."""
    @functools.wraps(view)
    def wrapped(**kwargs):
        if not session.get("admin"):
            flash("Please log in first.", "error")
            return redirect(url_for("login", next=request.path))
        return view(**kwargs)
    return wrapped


def safe_next(target: str | None) -> str:
    """Only allow redirects inside this site (prevents 'open redirect' attacks)."""
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("index")


# ------------------------------------------------------------------ public pages
@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    if q:
        posts = get_db().execute(
            "SELECT * FROM posts WHERE title LIKE ? OR body LIKE ? ORDER BY created_at DESC",
            (f"%{q}%", f"%{q}%")).fetchall()
    else:
        posts = get_db().execute("SELECT * FROM posts ORDER BY created_at DESC").fetchall()
    return render_template("index.html", posts=posts, q=q, tag=None)


@app.route("/tag/<tag>")
def by_tag(tag: str):
    rows = get_db().execute("SELECT * FROM posts ORDER BY created_at DESC").fetchall()
    posts = [p for p in rows if tag.lower() in tag_list(p["tags"])]
    return render_template("index.html", posts=posts, q="", tag=tag)


@app.route("/post/<slug>")
def post(slug: str):
    return render_template("post.html", post=get_post(slug))


@app.route("/about")
def about():
    return render_template("about.html")


@app.errorhandler(404)
def not_found(err):
    return render_template("404.html"), 404


# ------------------------------------------------------------------ admin
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user, password = request.form.get("username", ""), request.form.get("password", "")
        if user == app.config["ADMIN_USER"] and check_password_hash(app.config["ADMIN_PASSWORD_HASH"], password):
            session.clear()
            session["admin"] = True
            flash("Welcome back!", "ok")
            return redirect(safe_next(request.args.get("next")))
        flash("Wrong username or password.", "error")
    return render_template("login.html")


@app.post("/logout")
def logout():
    session.clear()
    flash("Logged out.", "ok")
    return redirect(url_for("index"))


@app.route("/new", methods=["GET", "POST"])
@login_required
def new_post():
    if request.method == "POST":
        errors = validate(request.form)
        if not errors:
            slug = create_post(request.form["title"], request.form["body"], request.form.get("tags", ""))
            flash("Post published.", "ok")
            return redirect(url_for("post", slug=slug))
        for e in errors:
            flash(e, "error")
    return render_template("form.html", post=None, form=request.form)


@app.route("/post/<slug>/edit", methods=["GET", "POST"])
@login_required
def edit_post(slug: str):
    existing = get_post(slug)
    if request.method == "POST":
        errors = validate(request.form)
        if not errors:
            new_slug = unique_slug(request.form["title"], exclude_id=existing["id"])
            db = get_db()
            db.execute("UPDATE posts SET slug = ?, title = ?, body = ?, tags = ?, updated_at = ? WHERE id = ?",
                       (new_slug, request.form["title"].strip(), request.form["body"].strip(),
                        clean_tags(request.form.get("tags", "")), datetime.now().isoformat(timespec="minutes"),
                        existing["id"]))
            db.commit()
            flash("Post updated.", "ok")
            return redirect(url_for("post", slug=new_slug))
        for e in errors:
            flash(e, "error")
    return render_template("form.html", post=existing, form=request.form or existing)


@app.post("/post/<slug>/delete")
@login_required
def delete_post(slug: str):
    existing = get_post(slug)
    db = get_db()
    db.execute("DELETE FROM posts WHERE id = ?", (existing["id"],))
    db.commit()
    flash(f"Deleted “{existing['title']}”.", "ok")
    return redirect(url_for("index"))
