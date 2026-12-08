# 03 — The Admin Site

## What it is

Django's admin is an auto-generated CRUD interface for your models. Register a model with one line and you get list pages, search, filters, forms with validation, and permission-aware editing — for free. It's the most famous of Django's "batteries".

## Why it matters

Most applications need an internal back-office: editors managing articles, support staff looking up orders, you fixing bad data. In most frameworks you build that by hand; in Django it costs minutes. The admin is often the reason teams pick Django at all.

⚠️ Framing matters: the admin is for **trusted staff**, not for end users. Never bolt public-facing features onto it — build real views (modules 04–08) for that.

## Enabling the admin

It's on by default in a new project:

```python
# settings.py — already present
INSTALLED_APPS = ["django.contrib.admin", "django.contrib.auth", ...]

# mysite/urls.py — already present
from django.contrib import admin
from django.urls import path

urlpatterns = [path("admin/", admin.site.urls)]
```

Then:

```bash
python manage.py migrate           # admin needs auth + sessions tables
python manage.py createsuperuser   # your login
python manage.py runserver         # visit http://127.0.0.1:8000/admin/
```

## Registering models

```python
# blog/admin.py
from django.contrib import admin
from .models import Post, Tag

admin.site.register(Post)   # bare-bones registration
admin.site.register(Tag)
```

That already works, but the list page shows only `__str__`. Real customization uses a `ModelAdmin`:

```python
@admin.register(Post)                     # decorator form — preferred
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "published", "created_at")
    list_filter = ("published", "created_at", "author")
    search_fields = ("title", "body")
    ordering = ("-created_at",)
```

## The workhorse options

- **`list_display`** — columns on the change-list page. Can include model fields, model methods, or `ModelAdmin` methods:

  ```python
  list_display = ("title", "author", "comment_count")

  @admin.display(description="Comments")
  def comment_count(self, obj):
      return obj.comments.count()
  ```

- **`search_fields`** — adds a search box. Use `__` to search across relations: `("title", "author__username")`. Prefix with `^` for starts-with, `=` for exact.

- **`list_filter`** — sidebar filters for booleans, choices, dates, and FKs.

- **`list_editable`** — edit fields directly in the list (`("published",)`). Fast for toggling flags. The field must also be in `list_display` and must not be the first column/link.

- **`prepopulated_fields`** — auto-fill slugs while typing: `{"slug": ("title",)}`.

- **`readonly_fields`**, **`fields`** / **`fieldsets`** — control the edit form: which fields, in what grouping, which are display-only.

- **`date_hierarchy = "created_at"`** — drill-down navigation by date.

- **`raw_id_fields` / `autocomplete_fields`** — replace giant `<select>` dropdowns for FKs with a lookup widget. Essential once a related table has thousands of rows (`autocomplete_fields` requires `search_fields` on the *related* model's admin).

## Inlines: edit children on the parent page

Edit comments directly on the post page:

```python
class CommentInline(admin.TabularInline):   # or StackedInline (vertical layout)
    model = Comment
    extra = 0                # no blank extra forms
    readonly_fields = ("created_at",)

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    inlines = [CommentInline]
```

## Customizing for real workflows

Two techniques cover 90% of real back-office needs:

**Custom actions** — bulk operations from the change list:

```python
@admin.action(description="Publish selected posts")
def make_published(modeladmin, request, queryset):
    queryset.update(published=True)

class PostAdmin(admin.ModelAdmin):
    actions = [make_published]
```

**Scoping and auto-filling by user** — e.g., authors only see their own drafts, and `author` is set automatically:

```python
class PostAdmin(admin.ModelAdmin):
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(author=request.user)

    def save_model(self, request, obj, form, change):
        if not change:                     # only on create
            obj.author = request.user
        super().save_model(request, obj, form, change)
```

Also worth knowing: `admin.site.site_header = "Blog administration"` rebrands the header in one line.

## ⚠️ Gotchas

- **Nothing shows up?** The app isn't in `INSTALLED_APPS`, or `admin.py` never registers the model (Django imports `admin.py` automatically — but only for installed apps).
- **Login rejected?** Only users with `is_staff=True` can enter the admin at all; what they can *edit* is governed by permissions (module 07).
- **N+1 on the change list**: a `list_display` column touching a relation runs a query per row. Fix with `list_select_related = ("author",)` or override `get_queryset()` with `select_related`.
- **`list_editable` + missing `list_display_links`** errors: the first column is the link by default and can't be editable.
- **ManyToMany fields can't go in `list_display`** directly — wrap them in a method that returns a string.

## Best practices

- Register every model you'll ever need to inspect, even with a bare `admin.site.register` — future-you debugging production data will be grateful.
- Start each `ModelAdmin` with `list_display`, `search_fields`, `list_filter`. That trio is 80% of the value.
- Keep business logic out of the admin: call model methods from actions rather than embedding logic in `admin.py`.
- In production, protect `/admin/` (strong passwords, 2FA via packages, possibly IP allow-listing) and consider changing the URL from the default.

See `admin_example.py` in this folder for a complete annotated `admin.py`.

## Try it

1. Take your module-02 models and register `Post` with `list_display`, `search_fields`, `list_filter`, and `date_hierarchy`.
2. Add a `CommentInline` and a "Publish selected posts" action.
3. Create a second, non-superuser account with `is_staff=True`, give it only "can change post" permission via the admin's own user editor, log in as them, and observe what changes.
