"""Annotated example URLconfs.

NOTE: Two files are shown here. The first block belongs at
<project>/urls.py (root URLconf); the second at <yourapp>/urls.py
(a file you create yourself). Not standalone-runnable.
"""

# ---------------------------------------------------------------------------
# ROOT URLconf  —  mysite/urls.py
# ---------------------------------------------------------------------------
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # Mount the blog app under /blog/. The app owns its internal URLs;
    # the project only decides the prefix. Move it to "articles/" any time —
    # named URLs mean nothing else changes.
    path("blog/", include("blog.urls")),
]


# ---------------------------------------------------------------------------
# APP URLconf  —  blog/urls.py
# ---------------------------------------------------------------------------
# from django.urls import path
# from . import views

app_name = "blog"  # namespace: reverse with "blog:post_detail"

app_urlpatterns = [  # in the real file this list is named `urlpatterns`
    # path("", views.post_list, name="post_list"),
    #
    # ORDER MATTERS: the literal "post/new/" must come before the converter
    # pattern below, or "new" would be captured as a slug/pk.
    # path("post/new/", views.post_create, name="post_create"),
    #
    # Path converters pass captured values as keyword args to the view:
    # path("post/<int:pk>/", views.post_detail, name="post_detail"),
    # path("tag/<slug:slug>/", views.posts_by_tag, name="posts_by_tag"),
    # path("archive/<int:year>/<int:month>/", views.archive, name="archive"),
]
