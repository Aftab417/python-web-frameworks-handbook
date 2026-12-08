"""Annotated example model file.

NOTE: This file belongs at  <yourapp>/models.py  inside a Django app that is
listed in INSTALLED_APPS. Django code is not single-file runnable — after
placing it, run `makemigrations` and `migrate`.
"""

from django.conf import settings
from django.db import models
from django.urls import reverse


class Tag(models.Model):
    """A label attached to posts. ManyToMany target."""

    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class PostQuerySet(models.QuerySet):
    """Custom QuerySet: chainable, reusable query logic lives here."""

    def published(self):
        return self.filter(published=True)

    def by_author(self, user):
        return self.filter(author=user)


class Post(models.Model):
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)  # blank=True: form may be empty; column is NOT NULL
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)  # set on INSERT only
    updated_at = models.DateTimeField(auto_now=True)      # set on every save()

    # Many posts -> one user. Reverse accessor: user.posts.all()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,           # never hardcode auth.User
        on_delete=models.CASCADE,
        related_name="posts",
    )

    # Hidden join table. Reverse accessor: tag.posts.all()
    tags = models.ManyToManyField(Tag, blank=True, related_name="posts")

    # Attach the custom QuerySet as the manager: Post.objects.published()
    objects = PostQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]  # default ordering for all queries

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        """Canonical URL for one post; used by templates, admin, CBVs."""
        return reverse("post_detail", kwargs={"pk": self.pk})


class Comment(models.Model):
    """Many comments -> one post: the classic ForeignKey shape."""

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments"
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment by {self.author} on {self.post}"
