# 04 — URLs and Views

## What it is

The **URLconf** (`urls.py`) maps URL paths to views. A **view** is a function (or class, module 08) that takes an `HttpRequest` and returns an `HttpResponse`. Together they are the routing + controller layer of MTV.

## Why it matters

Every request enters your code here. Clean URL design and thin, readable views are what make a Django codebase pleasant six months later — and named URLs are what let you restructure your site without breaking every link.

## URLconf basics

```python
# mysite/urls.py — the ROOT URLconf (settings.ROOT_URLCONF points here)
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("blog/", include("blog.urls")),   # delegate everything under /blog/ to the app
]
```

```python
# blog/urls.py — the APP URLconf (you create this file yourself)
from django.urls import path
from . import views

app_name = "blog"                          # URL namespace (see below)

urlpatterns = [
    path("", views.post_list, name="post_list"),                 # /blog/
    path("post/<int:pk>/", views.post_detail, name="post_detail"),  # /blog/post/7/
]
```

`include()` keeps apps self-contained: the app owns its internal URLs; the project decides where the app is mounted. That's what makes apps reusable.

### Path converters

`<type:name>` captures part of the path and passes it to the view as a keyword argument:

| Converter | Matches | Example |
|---|---|---|
| `str` | any text except `/` (the default) | `<str:username>` |
| `int` | digits, converted to `int` | `<int:pk>` |
| `slug` | letters, numbers, hyphens, underscores | `<slug:slug>` |
| `uuid` | a UUID | `<uuid:token>` |
| `path` | any text *including* `/` | `<path:subpath>` |

For patterns converters can't express, `re_path()` accepts a regex — rarely needed.

⚠️ Order matters: Django uses the **first** matching pattern. Put `path("post/new/", ...)` *before* `path("post/<slug:slug>/", ...)` or "new" will be captured as a slug.

## Function-based views

```python
# blog/views.py
from django.shortcuts import get_object_or_404, redirect, render
from .models import Post

def post_list(request):
    posts = Post.objects.filter(published=True).select_related("author")
    return render(request, "blog/post_list.html", {"posts": posts})

def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk, published=True)
    return render(request, "blog/post_detail.html", {"post": post})
```

`render(request, template, context)` is shorthand for: load the template, render it with the context dict, wrap it in an `HttpResponse`. It's the workhorse of classic Django.

### HttpRequest — what you get

- `request.method` — `"GET"`, `"POST"`, ...
- `request.GET` / `request.POST` — QueryDicts of query-string / form data (`request.GET.get("page", "1")`)
- `request.user` — the logged-in user or `AnonymousUser` (module 07)
- `request.FILES`, `request.headers`, `request.COOKIES`, `request.session`
- `request.body` — raw bytes (for JSON APIs)

### HttpResponse — what you return

```python
from django.http import HttpResponse, JsonResponse, HttpResponseNotFound
from django.shortcuts import redirect

HttpResponse("plain text or html")
JsonResponse({"status": "ok"})            # sets Content-Type: application/json
redirect("blog:post_detail", pk=post.pk)  # 302 to a named URL
redirect(post)                            # uses post.get_absolute_url()
HttpResponseNotFound("nope")              # or raise Http404("nope")
```

⚠️ Every code path in a view must return a response. A branch that falls off the end returns `None` and Django raises "didn't return an HttpResponse".

### get_object_or_404

```python
post = get_object_or_404(Post, pk=pk)
```

Equivalent to `Post.objects.get(pk=pk)` but raises `Http404` (a friendly 404 page) instead of `DoesNotExist` (a 500 error). Use it for any lookup driven by user-supplied URL data. There's also `get_list_or_404`.

## Named URLs and reverse()

Never hardcode URLs. Name every pattern and resolve by name:

```python
# in Python
from django.urls import reverse
url = reverse("blog:post_detail", kwargs={"pk": 7})   # "/blog/post/7/"
```

```django
{# in templates #}
<a href="{% url 'blog:post_detail' post.pk %}">{{ post.title }}</a>
```

The `blog:` prefix is the **namespace** from `app_name = "blog"`. Namespaces prevent name collisions between apps (two apps can both have a `"detail"` URL). If you later move the blog from `/blog/` to `/articles/`, every reverse-resolved link updates automatically — that's the whole point.

Give models a canonical URL too:

```python
class Post(models.Model):
    def get_absolute_url(self):
        return reverse("blog:post_detail", kwargs={"pk": self.pk})
```

## ⚠️ Gotchas

- **Trailing slashes**: Django URLs conventionally end with `/`. With `APPEND_SLASH=True` (default), GET requests to `/blog/post/7` redirect to `/blog/post/7/` — but POSTs don't survive the redirect. Always link to the canonical slashed form.
- **`include("blog.urls")` vs importing urlpatterns**: pass the dotted string; Django imports it lazily. Circular imports often trace back to importing views/urls at module top-level somewhere unusual.
- **`reverse()` at import time** (e.g., as a class attribute default) runs before URLconfs load — use `reverse_lazy` there (crucial for CBVs, module 08).
- **Shadowed names**: two patterns with the same `name` in one namespace — last one silently wins.

## Best practices

- Keep views thin: parse input, call model/service logic, render. If a view exceeds ~30 lines, something wants to move into a model method or form.
- One `urls.py` per app, always with `app_name`, always with named patterns.
- Prefer `pk` or `slug` in URLs; never trust or expose more than you need.
- Return `redirect(...)` after a successful POST (the Post/Redirect/Get pattern, module 06) so refresh doesn't resubmit.

See `views_example.py` and `urls_example.py` in this folder.

## Try it

1. Create a `blog/urls.py` with `app_name = "blog"` and wire it into the root URLconf under `/blog/`.
2. Write `post_list` and `post_detail` FBVs using `render` and `get_object_or_404`.
3. Add `get_absolute_url` to `Post` and use `{% url %}` in a template to link list → detail.
4. Break it on purpose: reorder patterns so a literal path is shadowed by a converter, and observe the failure — you'll recognize it instantly next time.
