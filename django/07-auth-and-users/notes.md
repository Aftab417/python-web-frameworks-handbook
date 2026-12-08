# 07 — Authentication and Users

## What it is

`django.contrib.auth` ships a complete authentication system: a `User` model, password hashing, sessions, login/logout/password-reset views, decorators to protect views, and a permissions/groups framework. It's installed and wired up in every new project.

## Why it matters

Auth is the part of a web app you must not get wrong, and the part with the most invisible details (password hashing, session fixation, timing attacks, reset-token expiry). Django's implementation is battle-tested — your job is to *use* it, not rebuild it.

## The User model

```python
from django.contrib.auth.models import User

user = User.objects.create_user("alice", "alice@example.com", "s3cret-pass")
# create_user HASHES the password. NEVER User(password="...") or .password = "..."
user.check_password("s3cret-pass")   # True — how you verify manually
```

Key fields: `username`, `email`, `first_name`, `last_name`, `is_active`, `is_staff` (may enter admin), `is_superuser` (all permissions), `date_joined`, `last_login`.

In views, `request.user` is always set: a real `User` if logged in, else `AnonymousUser` (`request.user.is_authenticated` is the check).

⚠️ When *referencing* the user model in your own code, never import it directly into models. Use:

```python
from django.conf import settings

class Post(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
```

and `get_user_model()` in views/forms. This keeps your code working if the user model is ever swapped.

## Login and logout — the built-in views

Django provides the views; you provide URLs and templates:

```python
# mysite/urls.py
urlpatterns = [
    path("accounts/", include("django.contrib.auth.urls")),
    # provides: login, logout, password_change, password_reset (+ confirm/done pages)
]
```

```python
# settings.py
LOGIN_URL = "login"                 # where @login_required redirects to
LOGIN_REDIRECT_URL = "blog:post_list"   # after successful login
LOGOUT_REDIRECT_URL = "blog:post_list"  # after logout
```

The login view expects a template at `registration/login.html`:

```django
{% extends "base.html" %}
{% block content %}
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit">Log in</button>
</form>
{% endblock %}
```

⚠️ **Django 5 removed logout-by-GET.** Logout must be a POST — render it as a small form with `{% csrf_token %}`, not an `<a>` link. Old tutorials get this wrong.

### Registration

There's no built-in signup view (sites differ too much), but there is a built-in form:

```python
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)            # log them in immediately
            return redirect("blog:post_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})
```

## Protecting views

```python
from django.contrib.auth.decorators import login_required

@login_required                      # anonymous users → LOGIN_URL?next=/current/path/
def post_create(request):
    ...
```

The `next` parameter sends users back where they were after logging in — the built-in login view handles it automatically. For CBVs, use `LoginRequiredMixin` (module 08).

Authorization beyond "is logged in" is usually an ownership check:

```python
post = get_object_or_404(Post, pk=pk, author=request.user)   # 404 if not yours
```

## Extending the user: decide EARLY

You'll want extra per-user data (bio, avatar). Two paths:

**1. Profile pattern** — a OneToOne side-table. Works with the default `User`, can be added any time:

```python
class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
# access: request.user.profile.bio
```

**2. Custom user model** — subclass `AbstractUser` and point settings at it:

```python
# accounts/models.py
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    bio = models.TextField(blank=True)

# settings.py
AUTH_USER_MODEL = "accounts.User"
```

⚠️ **The decision is one-way and must be made before your first migration.** Switching to a custom user model after `auth.User` rows and FKs exist is a genuinely painful data migration. The official recommendation: **start every new project with a custom user model, even if it's empty** (`class User(AbstractUser): pass`). If you're already committed to the default `User`, use the Profile pattern — it's perfectly fine, just one join away.

Rule of thumb: authentication-related changes (login by email, phone auth) → custom user. Extra display data (bio, avatar, preferences) → profile.

## Permissions and groups basics

Django auto-creates four permissions per model: `add_post`, `change_post`, `delete_post`, `view_post` (app-prefixed: `"blog.add_post"`).

```python
user.has_perm("blog.add_post")                 # check
from django.contrib.auth.decorators import permission_required

@permission_required("blog.add_post")           # protect a view
def post_create(request): ...
```

```django
{% if perms.blog.add_post %}<a href="...">New post</a>{% endif %}
```

**Groups** are named permission bundles: create an "Editors" group in the admin, grant it `change_post` + `delete_post`, add users to the group. Users inherit all their groups' permissions. This is the intended workflow — assign permissions to groups, not to individual users.

⚠️ Model permissions are **table-level**, not row-level ("can edit posts", not "can edit *this* post"). Row-level rules are ownership checks in your views, or a package like `django-guardian`.

## ⚠️ Gotchas

- Setting `user.password = "plain"` stores plaintext-ish garbage; use `create_user`/`set_password`.
- `is_staff` gates admin *access*; permissions gate what staff can do *inside* it. Superusers implicitly pass every `has_perm` check.
- `@login_required` protects pages, not data: a user can still POST to an edit URL for someone else's object unless you also check ownership.
- Password reset emails require email settings; in dev use `EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"` to print them to the terminal.

## Best practices

- New project? Custom user model on day one, even if empty.
- Use `django.contrib.auth.urls` + your own templates instead of writing auth views.
- Authorization = authentication check + ownership/permission check. Always both.
- Never roll your own password storage, session tokens, or reset flows.

The `project/` app implements login, logout, and registration end-to-end.

## Try it

1. Wire up `django.contrib.auth.urls`, write `registration/login.html`, set the three redirect settings, and log in/out (logout via POST form!).
2. Add the `register` view above and create an account through it.
3. Protect your post-create view with `@login_required` and verify the `?next=` round-trip.
4. In the admin, make an "Editors" group with change permission, add a user, and check `perms.blog.change_post` from a template.
