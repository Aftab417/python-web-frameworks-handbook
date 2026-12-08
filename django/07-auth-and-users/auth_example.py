"""Auth wiring: URLs, registration view, protected views, profile pattern.

NOTE: Blocks below belong in the indicated files inside a Django project.
Not standalone-runnable.
"""

# ---------------------------------------------------------------------------
# settings.py additions
# ---------------------------------------------------------------------------
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "blog:post_list"
LOGOUT_REDIRECT_URL = "blog:post_list"

# Dev-only: print password-reset emails to the console instead of sending.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"


# ---------------------------------------------------------------------------
# mysite/urls.py — mount the built-in auth views
# ---------------------------------------------------------------------------
from django.urls import include, path

urlpatterns = [
    # login, logout, password_change, password_reset + done/confirm pages.
    # You supply templates under templates/registration/.
    path("accounts/", include("django.contrib.auth.urls")),
    # path("accounts/register/", views.register, name="register"),
]


# ---------------------------------------------------------------------------
# views.py — registration + protected views
# ---------------------------------------------------------------------------
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render

User = get_user_model()  # NEVER import User directly in reusable code


def register(request):
    """No built-in signup view exists; this is the standard recipe."""
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()          # hashes the password correctly
            login(request, user)        # start their session immediately
            return redirect("blog:post_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required  # anonymous -> /accounts/login/?next=<this url>
def post_create(request):
    ...


@permission_required("blog.delete_post", raise_exception=True)  # 403, not redirect
def post_moderate(request, pk):
    ...


@login_required
def post_update(request, pk):
    # Authentication is not authorization: ALSO check ownership.
    # Filtering by author means "not yours" == 404.
    post = get_object_or_404(Post, pk=pk, author=request.user)  # noqa: F821
    ...


# ---------------------------------------------------------------------------
# models.py — the Profile pattern (OneToOne side-table)
# ---------------------------------------------------------------------------
from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    bio = models.TextField(blank=True)
    website = models.URLField(blank=True)

    def __str__(self):
        return f"Profile of {self.user.username}"


# ---------------------------------------------------------------------------
# The custom-user alternative (must be chosen BEFORE the first migration):
#
#   # accounts/models.py
#   from django.contrib.auth.models import AbstractUser
#   class User(AbstractUser):
#       pass  # add fields later without pain
#
#   # settings.py
#   AUTH_USER_MODEL = "accounts.User"
# ---------------------------------------------------------------------------
