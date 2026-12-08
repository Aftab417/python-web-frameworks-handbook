"""The five generic CBVs, fully wired, with the common overrides.

NOTE: The view classes belong at  <yourapp>/views.py  and the urlpatterns at
<yourapp>/urls.py. Assumes the Post model + PostForm from earlier modules.
Not standalone-runnable.
"""

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import path, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

# from .forms import CommentForm, PostForm
# from .models import Post


class PostListView(ListView):
    """Renders blog/post_list.html (convention: <app>/<model>_list.html)."""

    model = Post
    context_object_name = "posts"   # default is "object_list"
    paginate_by = 10                # adds page_obj / paginator to the context

    def get_queryset(self):
        """Dynamic filtering belongs here, not in get()."""
        qs = Post.objects.filter(published=True).select_related("author")
        tag = self.request.GET.get("tag")
        if tag:
            qs = qs.filter(tags__name=tag)
        return qs


class PostDetailView(DetailView):
    """Renders blog/post_detail.html; object looked up via <int:pk> in the URL."""

    model = Post
    queryset = Post.objects.filter(published=True)  # drafts 404 for visitors

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["comment_form"] = CommentForm()         # extra context for the template
        return ctx


class PostCreateView(LoginRequiredMixin, CreateView):
    """Renders blog/post_form.html; full GET/POST/validate/redirect cycle."""

    model = Post
    form_class = PostForm

    def form_valid(self, form):
        """The commit=False equivalent: set fields the form doesn't include."""
        form.instance.author = self.request.user
        return super().form_valid(form)
    # Success redirect defaults to self.object.get_absolute_url()


class AuthorRequiredMixin(UserPassesTestMixin):
    """Reusable ownership check: 403 unless the current user wrote the post."""

    def test_func(self):
        return self.get_object().author == self.request.user


class PostUpdateView(LoginRequiredMixin, AuthorRequiredMixin, UpdateView):
    # MIXIN ORDER MATTERS: mixins before the view class, auth before ownership.
    model = Post
    form_class = PostForm


class PostDeleteView(LoginRequiredMixin, AuthorRequiredMixin, DeleteView):
    """GET shows blog/post_confirm_delete.html; POST deletes."""

    model = Post
    # reverse_lazy, NOT reverse: class attributes evaluate at import time,
    # before URLconfs are loaded.
    success_url = reverse_lazy("blog:post_list")


# ---------------------------------------------------------------------------
# blog/urls.py — note .as_view() on every CBV
# ---------------------------------------------------------------------------
app_name = "blog"

urlpatterns = [
    path("", PostListView.as_view(), name="post_list"),
    path("post/new/", PostCreateView.as_view(), name="post_create"),
    path("post/<int:pk>/", PostDetailView.as_view(), name="post_detail"),
    path("post/<int:pk>/edit/", PostUpdateView.as_view(), name="post_update"),
    path("post/<int:pk>/delete/", PostDeleteView.as_view(), name="post_delete"),
]
