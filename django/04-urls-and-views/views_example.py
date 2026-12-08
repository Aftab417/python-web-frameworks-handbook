"""Annotated function-based views.

NOTE: This file belongs at  <yourapp>/views.py  inside a Django app, with the
matching URLconf from urls_example.py. Not standalone-runnable.
"""

from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

# from .models import Post, Tag


def post_list(request):
    """GET /blog/ — render a template with a context dict."""
    posts = Post.objects.filter(published=True).select_related("author")

    # Read query-string params safely (never request.GET["q"] — KeyError risk)
    query = request.GET.get("q", "")
    if query:
        posts = posts.filter(title__icontains=query)

    return render(request, "blog/post_list.html", {"posts": posts, "query": query})


def post_detail(request, pk):
    """GET /blog/post/<pk>/ — the pk kwarg comes from the <int:pk> converter."""
    # get_object_or_404: DoesNotExist becomes a friendly 404, not a 500.
    post = get_object_or_404(Post, pk=pk, published=True)
    return render(request, "blog/post_detail.html", {"post": post})


def posts_by_tag(request, slug):
    tag = get_object_or_404(Tag, name=slug)
    posts = tag.posts.filter(published=True)  # reverse M2M accessor
    return render(request, "blog/post_list.html", {"posts": posts, "tag": tag})


def publish_post(request, pk):
    """A POST-only action view, ending in a redirect (Post/Redirect/Get)."""
    if request.method != "POST":
        raise Http404
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.published = True
    post.save()
    # redirect() accepts a named URL + args, a model with get_absolute_url,
    # or a literal path. Named URL is the idiomatic choice:
    return redirect("blog:post_detail", pk=post.pk)


def post_list_json(request):
    """Tiny JSON endpoint without DRF — fine for one-offs (see module 09)."""
    data = [
        {"id": p.pk, "title": p.title, "url": reverse("blog:post_detail", args=[p.pk])}
        for p in Post.objects.filter(published=True)
    ]
    return JsonResponse({"posts": data})
