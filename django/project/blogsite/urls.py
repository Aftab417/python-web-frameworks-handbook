"""Root URLconf for blogsite.

The project decides WHERE things are mounted; apps own their internal URLs.
"""

from django.contrib import admin
from django.urls import include, path

from blog import views as blog_views

urlpatterns = [
    path("admin/", admin.site.urls),
    # Built-in auth views: login, logout, password change/reset.
    # Templates live in templates/registration/ (module 07).
    path("accounts/", include("django.contrib.auth.urls")),
    path("accounts/register/", blog_views.register, name="register"),
    # The blog app, mounted at the site root.
    path("", include("blog.urls")),
]
