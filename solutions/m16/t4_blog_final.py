# Reference solution for task m16-t4
# Run from the project root:  python solutions/m16/t4_blog_final.py

# Key parts – the complete app is projects/flask_blog/blog.py, the tests are
# projects/flask_blog/tests/test_blog.py (11 tests). Run them with:  python -m pytest -q
import functools
import os

from werkzeug.security import check_password_hash, generate_password_hash

app.config.update(
    SECRET_KEY=os.environ.get("BLOG_SECRET_KEY", "dev-only-change-me"),
    ADMIN_USER=os.environ.get("BLOG_ADMIN_USER", "admin"),
    ADMIN_PASSWORD_HASH=os.environ.get("BLOG_ADMIN_PASSWORD_HASH") or generate_password_hash("change-me"),
)


def login_required(view):
    @functools.wraps(view)
    def wrapped(**kwargs):
        if not session.get("admin"):
            flash("Please log in first.", "error")
            return redirect(url_for("login", next=request.path))
        return view(**kwargs)
    return wrapped


def safe_next(target: str | None) -> str:
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("index")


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
    return redirect(url_for("index"))
