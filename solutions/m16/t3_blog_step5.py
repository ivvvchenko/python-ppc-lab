# Reference solution for task m16-t3
# Run from the project root:  python solutions/m16/t3_blog_step5.py

# Excerpts – see projects/flask_blog/blog.py for the complete app
import markdown
from markupsafe import Markup


@app.template_filter("markdown")
def markdown_filter(text: str) -> Markup:
    # Only the admin writes posts, so this HTML is trusted. Never do this with visitors' text.
    return Markup(markdown.markdown(text, extensions=["fenced_code", "tables"]))


@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    if q:
        posts = get_db().execute("SELECT * FROM posts WHERE title LIKE ? OR body LIKE ? ORDER BY created_at DESC",
                                 (f"%{q}%", f"%{q}%")).fetchall()
    else:
        posts = get_db().execute("SELECT * FROM posts ORDER BY created_at DESC").fetchall()
    return render_template("index.html", posts=posts, q=q, tag=None)


@app.route("/post/<slug>/edit", methods=["GET", "POST"])
def edit_post(slug: str):
    existing = get_post(slug)                       # aborts with 404 if missing
    if request.method == "POST":
        errors = validate(request.form)
        if not errors:
            new_slug = unique_slug(request.form["title"], exclude_id=existing["id"])
            db = get_db()
            db.execute("UPDATE posts SET slug=?, title=?, body=?, tags=?, updated_at=? WHERE id=?",
                       (new_slug, request.form["title"].strip(), request.form["body"].strip(),
                        clean_tags(request.form.get("tags", "")), datetime.now().isoformat(timespec="minutes"),
                        existing["id"]))
            db.commit()
            flash("Post updated.", "ok")
            return redirect(url_for("post", slug=new_slug))
        for e in errors:
            flash(e, "error")
    return render_template("form.html", post=existing, form=request.form or existing)


@app.post("/post/<slug>/delete")                     # shortcut for route(..., methods=["POST"])
def delete_post(slug: str):
    existing = get_post(slug)
    db = get_db()
    db.execute("DELETE FROM posts WHERE id = ?", (existing["id"],))
    db.commit()
    flash(f"Deleted “{existing['title']}”.", "ok")
    return redirect(url_for("index"))
