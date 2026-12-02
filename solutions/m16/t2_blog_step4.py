# Reference solution for task m16-t2
# Run from the project root:  python solutions/m16/t2_blog_step4.py

# The relevant parts – the complete, tested version is projects/flask_blog/blog.py
import re
from datetime import datetime


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "post"


def unique_slug(title: str, exclude_id: int | None = None) -> str:
    base, n, slug = slugify(title), 1, slugify(title)
    while True:
        row = get_db().execute("SELECT id FROM posts WHERE slug = ?", (slug,)).fetchone()
        if row is None or row["id"] == exclude_id:
            return slug
        n += 1
        slug = f"{base}-{n}"


def clean_tags(text: str) -> str:
    tags = [t.strip().lower() for t in text.split(",") if t.strip()]
    return ", ".join(dict.fromkeys(tags))       # dict keys keep order and are unique


def validate(form) -> list[str]:
    errors = []
    if not form.get("title", "").strip():
        errors.append("Title is required.")
    if len(form.get("title", "")) > 120:
        errors.append("Title is longer than 120 characters.")
    if not form.get("body", "").strip():
        errors.append("The post needs some text.")
    return errors


@app.route("/new", methods=["GET", "POST"])
def new_post():
    if request.method == "POST":
        errors = validate(request.form)
        if not errors:
            slug = unique_slug(request.form["title"])
            db = get_db()
            db.execute("INSERT INTO posts (slug, title, body, tags, created_at) VALUES (?, ?, ?, ?, ?)",
                       (slug, request.form["title"].strip(), request.form["body"].strip(),
                        clean_tags(request.form.get("tags", "")), datetime.now().isoformat(timespec="minutes")))
            db.commit()
            flash("Post published.", "ok")
            return redirect(url_for("post", slug=slug))
        for e in errors:
            flash(e, "error")
    return render_template("form.html", post=None, form=request.form)
