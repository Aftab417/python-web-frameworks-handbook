# 02 — Models and the ORM

## What it is

A **model** is a Python class that maps to a database table. Each attribute is a column. The **ORM** (object-relational mapper) turns Python method calls into SQL, so you write `Post.objects.filter(published=True)` instead of `SELECT * FROM blog_post WHERE published = 1`.

## Why it matters

The ORM is the heart of Django. It gives you database portability (SQLite in dev, PostgreSQL in prod), protection from SQL injection, and — via **migrations** — version control for your database schema. Most Django bugs and most Django performance problems live at the ORM layer, so time invested here compounds.

## Defining models

```python
# blog/models.py
from django.conf import settings
from django.db import models


class Post(models.Model):
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)   # set once, on INSERT
    updated_at = models.DateTimeField(auto_now=True)       # set on every save()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts"
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
```

- Always define `__str__` — it's what the admin and the shell display.
- `Meta` holds table-level options: default `ordering`, `unique_together` / `constraints`, `verbose_name`.
- Django adds an auto-incrementing `id` primary key automatically unless you define one.

### Common field types

| Field | Use for | Notes |
|---|---|---|
| `CharField(max_length=...)` | short text | `max_length` is required |
| `TextField()` | long text | no length limit |
| `IntegerField()`, `FloatField()` | numbers | |
| `DecimalField(max_digits, decimal_places)` | money | never use FloatField for money |
| `BooleanField()` | true/false | give it a `default` |
| `DateTimeField()`, `DateField()` | timestamps | `auto_now_add` / `auto_now` |
| `EmailField()`, `URLField()`, `SlugField()` | validated text | validation runs in forms, not at DB level |
| `FileField()`, `ImageField()` | uploads | stores a *path*; files live on disk/S3 |
| `JSONField()` | structured blobs | supported on all backends in modern Django |

⚠️ `null` vs `blank`: `null=True` is about the **database** (column allows NULL); `blank=True` is about **form validation** (field may be empty). For text fields, convention is `blank=True` only — avoid `null=True` on CharField/TextField or you get two kinds of "empty" (`""` and `NULL`).

## Migrations workflow

Migrations are Python files describing schema changes. The cycle, every time you touch `models.py`:

```bash
python manage.py makemigrations   # 1. generate a migration from model changes
python manage.py migrate          # 2. apply it to the database
```

Also useful:

```bash
python manage.py showmigrations       # what's applied / pending
python manage.py sqlmigrate blog 0001 # show the SQL a migration will run
```

⚠️ Gotchas:
- Adding a non-nullable field to a table with existing rows makes `makemigrations` prompt for a default. Think before mashing Enter — that default is written into every existing row.
- **Commit migration files to git.** They are code. Teams that .gitignore them end up with divergent databases.
- Don't hand-edit applied migrations. Make a new one.

## Querying: managers and QuerySets

Every model gets a default manager, `objects`. Its methods return **QuerySets**:

```python
Post.objects.all()                          # everything
Post.objects.filter(published=True)         # WHERE published = true
Post.objects.exclude(author=some_user)      # WHERE NOT ...
Post.objects.get(pk=1)                      # exactly one row — raises if 0 or 2+
Post.objects.count()
Post.objects.order_by("-created_at")
Post.objects.filter(published=True).first() # first match or None
```

### Field lookups (the double underscore)

```python
Post.objects.filter(title__icontains="django")     # case-insensitive LIKE
Post.objects.filter(created_at__year=2026)
Post.objects.filter(id__in=[1, 2, 3])
Post.objects.filter(author__username="alice")      # ← joins across relations!
```

That last one is the superpower: `__` traverses foreign keys and generates a JOIN.

### Q objects: OR and complex logic

`filter(a=1, b=2)` is always AND. For OR (or NOT), use `Q`:

```python
from django.db.models import Q

Post.objects.filter(Q(title__icontains="django") | Q(body__icontains="django"))
Post.objects.filter(Q(published=True) & ~Q(author=request.user))
```

⚠️ `get()` raises `Post.DoesNotExist` when nothing matches and `MultipleObjectsReturned` when several do. In views, prefer `get_object_or_404` (module 04). Use `get()` only for lookups that *should* be unique.

## Relationships

```python
class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    tags = models.ManyToManyField(Tag, blank=True, related_name="posts")

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
```

- **ForeignKey** — many-to-one. Many posts, one author. `on_delete` is mandatory: `CASCADE` (delete children too), `PROTECT` (refuse to delete parent), `SET_NULL` (needs `null=True`).
- **ManyToManyField** — Django creates a hidden join table. `post.tags.add(tag)`, `post.tags.remove(tag)`, `post.tags.all()`.
- **OneToOneField** — a ForeignKey with a uniqueness constraint. Classic use: user profiles.

### related_name

`related_name` names the *reverse* accessor. With `related_name="posts"` you write `user.posts.all()`; without it you'd get the awkward default `user.post_set.all()`. Always set it.

## QuerySet laziness

QuerySets don't hit the database when created — only when **evaluated**: iterating, `len()`, `list()`, slicing with a step, `bool()`, printing in the shell.

```python
qs = Post.objects.filter(published=True)   # no SQL yet
qs = qs.order_by("-created_at")            # still no SQL — chaining is free
for post in qs:                            # NOW one query runs
    ...
```

Laziness lets you build queries incrementally (e.g., add filters conditionally) with no cost. Evaluated QuerySets also cache their results — iterating the same `qs` twice runs one query, but calling `.filter()` again makes a *new*, un-evaluated QuerySet.

## The N+1 problem: select_related and prefetch_related

The most common Django performance bug:

```python
for post in Post.objects.all():        # 1 query
    print(post.author.username)        # +1 query PER POST  → N+1 total
```

Fixes:

```python
# ForeignKey / OneToOne → SQL JOIN, single query
Post.objects.select_related("author")

# ManyToMany / reverse FK → 2 queries + in-Python join
Post.objects.prefetch_related("tags")
Post.objects.prefetch_related("comments__author")   # can traverse deeper

# combine freely
Post.objects.select_related("author").prefetch_related("tags")
```

Rule of thumb: `select_related` for "to-one" relations, `prefetch_related` for "to-many".

## ⚠️ Gotchas

- `filter()` returns a QuerySet (possibly empty, never raises); `get()` returns an instance (and raises). Mixing them up is a classic bug.
- `auto_now_add`/`auto_now` fields are not editable and won't show in forms or admin by default.
- `.update()` on a QuerySet bypasses `save()` and signals — fast, but custom `save()` logic won't run.
- Slicing before evaluation is a SQL `LIMIT` (`Post.objects.all()[:5]` is cheap); slicing a *list* you already built is not.
- Ordering is not guaranteed without `order_by()` or `Meta.ordering` — Postgres will surprise you.

## Best practices

- Fat models, thin views: put data logic (`post.publish()`, custom QuerySet methods) on the model or a custom manager.
- Add `__str__` and `get_absolute_url()` to every model.
- Use `python manage.py shell` constantly while learning — it's the best ORM playground.
- When pages get slow, count queries first (django-debug-toolbar), then reach for `select_related`/`prefetch_related`.

See `models_example.py` and `queries_example.py` in this folder for a complete annotated model file and a query tour.

## Try it

1. In a scratch project, create the `Tag`/`Post` models above (use `settings.AUTH_USER_MODEL` for author), run the migration cycle.
2. In `manage.py shell`, create a user, three posts, and two tags; attach tags to posts.
3. Write queries for: all published posts newest-first; posts by title *or* body containing "django"; all posts for a given tag using the reverse accessor.
4. Turn on SQL echo (`import logging; logging.basicConfig(); logging.getLogger("django.db.backends").setLevel(logging.DEBUG)` in the shell with DEBUG=True) and watch what `select_related("author")` changes.
