# Blog — the handbook's complete example project

A working Django 5 blog (`blogsite` project, `blog` app) that exercises every module of the handbook: posts with tags and comments, create/edit/delete for logged-in authors, login/registration, a customized admin, and CBVs where they earn their keep.

## Requirements

- Python 3.10+

## Setup and run

From this `project/` directory:

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt   # (or just: pip install django)

# 3. Create the database schema
python manage.py makemigrations blog
python manage.py migrate

# 4. Create an admin account
python manage.py createsuperuser

# 5. Run the dev server
python manage.py runserver
```

Then:

- http://127.0.0.1:8000/ — post list (empty at first)
- http://127.0.0.1:8000/admin/ — admin; create a few **Tags** here (tags are picked from existing ones when writing posts)
- Register a second account via **Sign up** in the nav, log in, and create posts at **New post**
- Untick "published" to save a draft — drafts are visible only to their author

## Where each feature maps to the handbook

| Feature | Files | Module |
|---|---|---|
| Project/app layout, settings | `manage.py`, `blogsite/settings.py` | 01 |
| `Post`, `Tag`, `Comment` models, M2M tags, `related_name`, custom QuerySet | `blog/models.py` | 02 |
| Admin with `list_display`, filters, search, comment inline, publish action | `blog/admin.py` | 03 |
| Namespaced URLconf, path converters, `include()`, `get_object_or_404` | `blogsite/urls.py`, `blog/urls.py`, `blog/views.py` | 04 |
| Base template, inheritance, partial include, `{% static %}` | `templates/`, `static/css/style.css` | 05 |
| `PostForm` / `CommentForm` with custom validation, CSRF, POST handling | `blog/forms.py`, `templates/blog/post_form.html` | 06 |
| Login/logout (built-in views), registration, `LoginRequiredMixin`, ownership checks | `blogsite/urls.py`, `blog/views.py`, `templates/registration/` | 07 |
| ListView/DetailView/CreateView/UpdateView/DeleteView + mixins; FBVs where simpler | `blog/views.py` | 08 |
| Tests to write yourself, deployment notes | see module 10 | 10 |

(Module 09, DRF, is intentionally left as an exercise: add `rest_framework` and expose `/api/posts/` following `../09-django-rest-framework/`.)

## Project structure

```
project/
├── manage.py
├── requirements.txt
├── blogsite/            # project package: settings, root URLs, entry points
├── blog/                # the app: models, views, urls, forms, admin
├── templates/           # base.html, blog/ pages, registration/ pages
└── static/css/style.css
```

## Notes

- The database is SQLite (`db.sqlite3`, created on first `migrate`). Delete it to start over (then re-run `migrate` and `createsuperuser`).
- `settings.py` uses a hardcoded dev-only `SECRET_KEY` and `DEBUG=True`. Both are commented with what must change for production — see module 10.
