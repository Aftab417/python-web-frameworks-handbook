"""Blog views: CBVs for standard CRUD (module 08), FBVs where simpler.

Templates live in the project-level templates/ dir, following CBV naming
conventions (blog/post_list.html, blog/post_detail.html, ...).
"""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import CommentForm, PostForm
from .models import Post, Tag


class PostListView(ListView):
    """Homepage: published posts, newest first, optional ?tag= filter."""

    model = Post
    context_object_name = "posts"
    paginate_by = 10

    def get_queryset(self):
        qs = Post.objects.published().with_related()
        tag = self.request.GET.get("tag")
        if tag:
            qs = qs.filter(tags__name=tag)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["all_tags"] = Tag.objects.all()
        ctx["active_tag"] = self.request.GET.get("tag", "")
        return ctx


class PostDetailView(DetailView):
    """One post with its comments and a comment form."""

    model = Post

    def get_queryset(self):
        # Drafts are visible only to their author; everyone else gets a 404.
        qs = Post.objects.with_related().prefetch_related("comments__author")
        if self.request.user.is_authenticated:
            return qs.filter(Q(published=True) | Q(author=self.request.user))
        return qs.published()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["comment_form"] = CommentForm()
        return ctx


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm

    def form_valid(self, form):
        form.instance.author = self.request.user  # field the form doesn't include
        messages.success(self.request, "Post created.")
        return super().form_valid(form)  # redirects to get_absolute_url()


class AuthorRequiredMixin(UserPassesTestMixin):
    """403 unless the current user wrote the post (module 07: authorization)."""

    def test_func(self):
        return self.get_object().author == self.request.user


class PostUpdateView(LoginRequiredMixin, AuthorRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm

    def form_valid(self, form):
        messages.success(self.request, "Post updated.")
        return super().form_valid(form)


class PostDeleteView(LoginRequiredMixin, AuthorRequiredMixin, DeleteView):
    model = Post
    success_url = reverse_lazy("blog:post_list")  # reverse_lazy: import-time safe

    def form_valid(self, form):
        messages.success(self.request, "Post deleted.")
        return super().form_valid(form)


@login_required
def add_comment(request, pk):
    """POST-only FBV — a one-off action, so a function beats a CBV here."""
    post = get_object_or_404(Post, pk=pk, published=True)
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, "Comment added.")
    return redirect(post)  # Post/Redirect/Get


def register(request):
    """Signup (module 07): no built-in view exists, so this is the recipe."""
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}!")
            return redirect("blog:post_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})
