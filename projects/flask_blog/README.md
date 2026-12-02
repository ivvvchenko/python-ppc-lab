# PPC Notes – Flask blog (reference project for Module 16)

```bash
cd projects/flask_blog
flask --app blog init-db          # creates instance/blog.db with 3 sample posts
flask --app blog run --debug      # http://127.0.0.1:5000
python -m pytest -q               # 11 tests
```

Admin login for local development: **admin / change-me**.

For anything public, set your own secrets as environment variables:

```bash
# a long random secret key for signing the session cookie
python -c "import secrets; print(secrets.token_hex(32))"
# a password hash for your admin password
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('your-password'))"
```

Then set `BLOG_SECRET_KEY`, `BLOG_ADMIN_USER` and `BLOG_ADMIN_PASSWORD_HASH` (in `.env` locally,
or in your hosting platform's settings). Module 17 shows how to deploy it.
