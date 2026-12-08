# 08 — Class-Based Views

## What it is

A class-based view (CBV) is a view written as a class instead of a function. Django ships **generic** CBVs that implement the standard CRUD pages — list, detail, create, update, delete — so a complete "show all posts" view becomes three lines.

## Why it matters

Most views are boilerplate: fetch objects, render template; or show form, validate, save, redirect. Generic CBVs encode those patterns once, correctly (including Post/Redirect/Get, 404s, and pagination). Learning them means writing dramatically less code — *and* learning to recognize when they're the wrong tool.

## FBV vs CBV: the same view twice

```python
# Function-based
def post_list(request):
    posts = Post.objects.filter(published=True)
    return render(request, "blog/post_list.html", {"posts": posts})

# Class-based
from django.views.generic import ListView

class PostListView(ListView):
    model = Post
    queryset = Post.objects.filter(published=True)
    context_object_name = "posts"          # default would be "object_list"
```

Wiring into URLs — note `.as_view()`:

```python
path("", PostListView.as_view(), name="post_list"),
```

⚠️ Forgetting `.as_view()` is the classic CBV error — you'll get a cryptic TypeError about missing arguments.

## The generic views

### ListView / DetailView (read)

```python
class PostListView(ListView):
    model = Post
    paginate_by = 10                       # free pagination (page_obj in context)

    def get_queryset(self):                # dynamic filtering goes here
        qs = Post.objects.filter(published=True).select_related("author")
        tag = self.request.GET.get("tag")
        return qs.filter(tags__name=tag) if tag else qs

class PostDetailView(DetailView):
    model = Post                           # looks up by <int:pk> or <slug:slug> from the URL

    def get_context_data(self, **kwargs):  # add extra context
        ctx = super().get_context_data(**kwargs)
        ctx["comment_form"] = CommentForm()
        return ctx
```

Default template names are derived automatically: `blog/post_list.html`, `blog/post_detail.html` (`<app>/<model>_list.html` / `_detail.html`). Follow the convention and you never set `template_name`.

### CreateView / UpdateView (forms)

```python
from django.views.generic import CreateView, UpdateView

class PostCreateView(CreateView):
    model = Post
    form_class = PostForm                  # or fields = ["title", "body"]

    def form_valid(self, form):            # the hook for "commit=False"-style logic
        form.instance.author = self.request.user
        return super().form_valid(form)
```

Both render `blog/post_form.html`, handle GET/POST/validation/re-render, and on success redirect to `get_success_url()` — which defaults to the object's `get_absolute_url()`. Another reason to define that method on models.

### DeleteView

```python
from django.urls import reverse_lazy
from django.views.generic import DeleteView

class PostDeleteView(DeleteView):
    model = Post
    success_url = reverse_lazy("blog:post_list")   # ⚠️ reverse_lazy, not reverse
```

GET shows a confirmation page (`blog/post_confirm_delete.html`); POST deletes. `reverse_lazy` is required because class attributes are evaluated at import time, before URLconfs load.

## Mixins

Mixins are small classes adding one behavior, composed via inheritance — **order matters, mixins go first**:

```python
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    form_class = PostForm

    def test_func(self):                   # UserPassesTestMixin: 403 if False
        return self.get_object().author == self.request.user
```

- `LoginRequiredMixin` — CBV equivalent of `@login_required`.
- `UserPassesTestMixin` — arbitrary per-request check (ownership, above).
- `PermissionRequiredMixin` — `permission_required = "blog.add_post"`.

## How it works underneath (just enough)

`as_view()` returns a function that instantiates the class per-request and calls `dispatch()`, which routes by HTTP method: GET → `get()`, POST → `post()`. Generic views break those into hooks — `get_queryset`, `get_object`, `get_context_data`, `form_valid`, `get_success_url` — and customization means overriding the *narrowest* hook that does what you need.

## When CBVs help and when they hurt

**Use a CBV when** the view *is* one of the standard patterns: lists with pagination, detail pages, model form create/edit, delete-with-confirm. You override one or two hooks and ship.

**Use an FBV when** the logic doesn't fit a generic shape: multi-form pages, wizard steps, unusual branching, one-off actions ("publish this post"), webhook endpoints. A 15-line FBV you can read top-to-bottom beats a CBV with five overridden methods where control flow ping-pongs through the class hierarchy.

The honest failure mode of CBVs is **indirection**: when behavior comes from `LoginRequiredMixin` → `UserPassesTestMixin` → `UpdateView` → `ModelFormMixin` → ..., debugging means archaeology. The site [ccbv.co.uk](https://ccbv.co.uk) flattens every generic CBV's full API and is indispensable — bookmark it.

Rule of thumb: *start* with the generic CBV; the moment you're fighting it (overriding `get`/`post` wholesale, passing state between hooks via `self`), rewrite as an FBV without guilt. Both are first-class Django.

## ⚠️ Gotchas

- Missing `.as_view()` in the URLconf.
- `reverse()` in a class attribute → circular import/`ImproperlyConfigured`; use `reverse_lazy`.
- Mixin order: `(UpdateView, LoginRequiredMixin)` silently skips the auth check — mixins must come **before** the view class.
- `context_object_name` defaults: `object_list` in ListView, `object` in DetailView — templates written for FBVs won't see your `posts` variable unless you set it.
- Overriding `get_queryset` on DetailView also scopes the 404 behavior — filtering by `published=True` there means drafts 404 for visitors. Feature, not bug — just be aware.

## Best practices

- Follow template-name conventions instead of setting `template_name` everywhere.
- Prefer overriding `get_queryset`/`form_valid`/`get_context_data` over `get`/`post`.
- Keep a mental (or literal) FBV translation of any CBV you write — if you can't say what it does as a function, it's too clever.

See `cbv_example.py` in this folder; the `project/` app uses CBVs for all post CRUD.

## Try it

1. Rewrite your module-04 FBVs as `PostListView` (with `paginate_by=5`) and `PostDetailView` using default template names.
2. Add `PostCreateView` and `PostUpdateView` with `form_valid` setting the author and `LoginRequiredMixin` + ownership `test_func`.
3. Add `PostDeleteView` with `reverse_lazy`.
4. Open one of your views on ccbv.co.uk and trace which class actually implements `get()` — once you've done this once, CBV debugging stops being scary.
