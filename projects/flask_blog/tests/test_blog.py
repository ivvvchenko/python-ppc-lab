"""Run from the flask_blog folder:  python -m pytest -q"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from blog import app, init_db  # noqa: E402


@pytest.fixture
def client(tmp_path):
    app.config.update(TESTING=True, DATABASE=str(tmp_path / "test.db"))
    with app.app_context():
        init_db()
    with app.test_client() as client:
        yield client


def login(client, password="change-me"):
    return client.post("/login", data={"username": "admin", "password": password}, follow_redirects=True)


def test_index_lists_sample_posts(client):
    page = client.get("/").get_data(as_text=True)
    assert "Never average a ratio" in page and "How to spot a tracking break" in page


def test_post_page_renders_markdown(client):
    page = client.get("/post/never-average-a-ratio").get_data(as_text=True)
    assert "<strong>Sum the components first, then divide.</strong>" in page


def test_unknown_post_is_404(client):
    resp = client.get("/post/does-not-exist")
    assert resp.status_code == 404 and "Page not found" in resp.get_data(as_text=True)


def test_search_and_tags(client):
    assert "Search-term n-grams" in client.get("/?q=explode").get_data(as_text=True)
    page = client.get("/tag/tracking").get_data(as_text=True)
    assert "tracking break" in page and "Never average" not in page


def test_new_post_requires_login(client):
    resp = client.get("/new")
    assert resp.status_code == 302 and "/login" in resp.headers["Location"]


def test_wrong_password(client):
    assert "Wrong username or password" in login(client, "nope").get_data(as_text=True)


def test_create_edit_delete(client):
    login(client)
    resp = client.post("/new", data={"title": "ROAS targets", "body": "Hello", "tags": "Bidding, bidding"},
                       follow_redirects=True)
    page = resp.get_data(as_text=True)
    assert "Post published" in page and "#bidding" in page and page.count("#bidding") == 1
    client.post("/post/roas-targets/edit", data={"title": "ROAS targets 2027", "body": "Updated", "tags": ""})
    assert client.get("/post/roas-targets-2027").status_code == 200
    client.post("/post/roas-targets-2027/delete")
    assert client.get("/post/roas-targets-2027").status_code == 404


def test_duplicate_titles_get_unique_slugs(client):
    login(client)
    client.post("/new", data={"title": "Never average a ratio", "body": "again"})
    assert client.get("/post/never-average-a-ratio-2").status_code == 200


def test_validation(client):
    login(client)
    page = client.post("/new", data={"title": "", "body": ""}, follow_redirects=True).get_data(as_text=True)
    assert "Title is required" in page and "needs some text" in page


def test_no_open_redirect(client):
    resp = client.post("/login?next=//evil.example", data={"username": "admin", "password": "change-me"})
    assert resp.headers["Location"] == "/"


def test_html_in_titles_is_escaped(client):
    login(client)
    client.post("/new", data={"title": "<script>alert(1)</script>", "body": "x"})
    assert "<script>alert(1)</script>" not in client.get("/").get_data(as_text=True)
