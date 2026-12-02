# Reference solution for task m16-t1
# Run from the project root:  python solutions/m16/t1_blog_step2.py

from flask import Flask, abort, render_template

app = Flask(__name__)

POSTS = {
    "never-average-a-ratio": {"title": "Never average a ratio", "created": "2026-11-01",
                              "body": "Sum the components first, then divide."},
    "n-grams-in-ten-lines": {"title": "Search-term n-grams in ten lines", "created": "2026-11-08",
                             "body": "Split, explode, group, sort."},
    "spot-a-tracking-break": {"title": "How to spot a tracking break", "created": "2026-11-15",
                              "body": "All campaigns lose conversions on the same day? Check the tag."},
}


@app.route("/")
def index():
    posts = sorted(POSTS.items(), key=lambda kv: kv[1]["created"], reverse=True)
    return render_template("index.html", posts=posts)


@app.route("/post/<slug>")
def post(slug: str):
    if slug not in POSTS:
        abort(404)
    return render_template("post.html", post=POSTS[slug])


@app.route("/about")
def about():
    return render_template("about.html")


@app.errorhandler(404)
def not_found(err):
    return render_template("404.html"), 404

# templates/index.html (extends base.html):
#   {% for slug, p in posts %}
#     <h2><a href="{{ url_for('post', slug=slug) }}">{{ p.title }}</a></h2>
#     <p class="meta">{{ p.created }}</p>
#   {% endfor %}
# The full templates are in projects/flask_blog/templates/.
