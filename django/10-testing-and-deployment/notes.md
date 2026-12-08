# 10 — Testing and Deployment

## Part 1: Testing

### What it is

Django extends `unittest` with `TestCase` (each test runs in a rolled-back database transaction against a throwaway test database) and a **test client** that simulates HTTP requests without a running server.

```bash
python manage.py test              # run everything
python manage.py test blog        # one app
python manage.py test blog.tests.PostModelTests.test_str   # one test
```

### Why it matters

Django apps are integration-heavy — models, URLs, views, templates, auth all interlock. The framework's test tools make integration tests cheap enough to actually write, and a Django app with view tests catches a remarkable share of regressions.

### Testing models

```python
# blog/tests.py
from django.contrib.auth import get_user_model
from django.test import TestCase
from .models import Post

class PostModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):                      # once per class — fast
        cls.user = get_user_model().objects.create_user("alice", password="pw")
        cls.post = Post.objects.create(title="Hello", author=cls.user, published=True)

    def test_str(self):
        self.assertEqual(str(self.post), "Hello")

    def test_published_manager(self):
        Post.objects.create(title="Draft", author=self.user, published=False)
        self.assertEqual(Post.objects.published().count(), 1)
```

`setUpTestData` creates shared objects once per class (fast); `setUp` runs before *each* test (use for per-test mutable state).

### Testing views with the test client

```python
from django.test import TestCase
from django.urls import reverse

class PostViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user("alice", password="pw")
        cls.post = Post.objects.create(title="Hello", author=cls.user, published=True)

    def test_list_shows_published_post(self):
        response = self.client.get(reverse("blog:post_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hello")
        self.assertTemplateUsed(response, "blog/post_list.html")

    def test_create_requires_login(self):
        response = self.client.get(reverse("blog:post_create"))
        self.assertRedirects(response, "/accounts/login/?next=/post/new/")

    def test_create_post(self):
        self.client.login(username="alice", password="pw")
        response = self.client.post(reverse("blog:post_create"),
                                    {"title": "New", "body": "text"})
        self.assertEqual(Post.objects.filter(title="New").count(), 1)
```

The client handles cookies/sessions, follows the full middleware + URL + view + template stack, and `assertRedirects`/`assertContains`/`assertTemplateUsed` cover most assertions you need.

### Testing forms

```python
class PostFormTests(TestCase):
    def test_rejects_untitled(self):
        form = PostForm(data={"title": "untitled", "body": "x"})
        self.assertFalse(form.is_valid())
        self.assertIn("title", form.errors)
```

Forms are plain classes — the easiest and highest-value unit tests in Django.

### Fixtures and factories (overview)

- **Fixtures** are serialized data files (`manage.py dumpdata` → JSON) loaded via `fixtures = ["posts.json"]`. Built-in but brittle: they rot as models change, and fail with opaque errors.
- **Factories** (the `factory_boy` package) build objects in code with sensible defaults: `PostFactory(title="Hello")` creates the post *and* its author. Modern Django teams overwhelmingly prefer factories (or plain helper functions like the `setUpTestData` blocks above) over fixtures.

Rule of thumb: start with `setUpTestData` helpers; reach for `factory_boy` when object graphs get deep; use fixtures only for genuinely static reference data.

### ⚠️ Testing gotchas

- Tests use a **separate, empty test database** — your dev data is invisible to tests (and safe from them).
- `TestCase` wraps each test in a transaction; code that depends on real commits (threads, `on_commit` callbacks) needs `TransactionTestCase`.
- Hardcoded URLs in tests break when routes move — always `reverse()`.
- `self.client.login()` needs a password set via `create_user`/`set_password` (hashed), not a raw field assignment.

---

## Part 2: Deployment

### What changes in production

The dev server, DEBUG error pages, and auto-served static files all go away. Production is: **gunicorn** (or uvicorn) running your WSGI/ASGI app, usually behind a reverse proxy, with static files pre-collected and settings supplied via environment variables.

### The deployment checklist

Django ships a checker — run it and take it seriously:

```bash
python manage.py check --deploy
```

The essentials:

1. **`DEBUG = False`** — with DEBUG on, error pages leak settings, code, and environment to the world. The single most important line.
2. **`ALLOWED_HOSTS = ["example.com", "www.example.com"]`** — required once DEBUG is off; blocks Host-header attacks.
3. **`SECRET_KEY` from the environment** — it signs sessions and password-reset tokens; a leaked key means forged logins. Never commit it:

   ```python
   import os
   SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]           # crash if unset — good
   DEBUG = os.environ.get("DJANGO_DEBUG", "") == "1"
   ```

   (Locally, a `.env` file + `python-dotenv` or `django-environ`; the file goes in `.gitignore`.)
4. **Static files**: set `STATIC_ROOT`, run `collectstatic`, serve with WhiteNoise:

   ```bash
   pip install whitenoise
   ```

   ```python
   STATIC_ROOT = BASE_DIR / "staticfiles"
   MIDDLEWARE = [
       "django.middleware.security.SecurityMiddleware",
       "whitenoise.middleware.WhiteNoiseMiddleware",     # right after SecurityMiddleware
       ...
   ]
   STORAGES = {  # hashed filenames + compression
       "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
       "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
   }
   ```

   ```bash
   python manage.py collectstatic --noinput
   ```

5. **A real app server**:

   ```bash
   pip install gunicorn
   gunicorn mysite.wsgi:application --bind 0.0.0.0:8000 --workers 3
   ```

   (gunicorn is Unix-only; it runs fine in Docker/WSL on a Windows dev machine.)
6. **A real database** — PostgreSQL via `DATABASE_URL` (the `dj-database-url` package parses it). SQLite is fine for dev, wrong for concurrent production traffic.
7. **HTTPS hardening** — behind TLS, set `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, and `SECURE_HSTS_SECONDS`. `check --deploy` walks you through all of them.
8. **Run migrations on deploy** — `python manage.py migrate --noinput` belongs in your release step.

### Brief Docker example

```dockerfile
# Dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python manage.py collectstatic --noinput

EXPOSE 8000
CMD ["gunicorn", "mysite.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
```

```bash
docker build -t mysite .
docker run -e DJANGO_SECRET_KEY=... -e DJANGO_ALLOWED_HOSTS=example.com -p 8000:8000 mysite
```

(Real setups add a Postgres container via docker-compose and run `migrate` as a release command.)

### ⚠️ Deployment gotchas

- Setting `DEBUG=False` locally and getting 400s? You forgot `ALLOWED_HOSTS`. Getting unstyled pages? You forgot `collectstatic`/WhiteNoise — the dev server was serving static files for you.
- `collectstatic` needs `STATIC_ROOT` set, and it must differ from `STATICFILES_DIRS`.
- Environment-variable typos fail silently with `os.environ.get(..., default)` — use hard `os.environ[...]` for secrets so misconfiguration crashes loudly at boot.
- gunicorn serves Python, not files: without WhiteNoise you need nginx (or a CDN) for `/static/`.

### Best practices

- Test the deployed configuration: run `DEBUG=False` + gunicorn + WhiteNoise locally (or in Docker) before shipping.
- Keep `requirements.txt` pinned (`pip freeze`), one obvious deploy script, and `check --deploy` in CI.
- Back up the database before running migrations in production.

## Try it

1. Write the three test classes above for your blog app (model `__str__`, list view content, login-required redirect, form rejection) and run `manage.py test`.
2. Run `python manage.py check --deploy` and fix every warning you can.
3. Move `SECRET_KEY` and `DEBUG` to environment variables and confirm the app still boots.
4. Add WhiteNoise + `STATIC_ROOT`, run `collectstatic`, then serve with `DEBUG=False` and verify CSS still loads — that round-trip is 80% of real-world deployment pain, experienced safely at home.
