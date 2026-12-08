"""Complete example test module for the blog app.

NOTE: This file belongs at  <yourapp>/tests.py  (or a tests/ package) inside a
Django app. Run with `python manage.py test`. Assumes the Post model, PostForm,
and URL names from earlier modules. Not standalone-runnable.
"""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

# from .forms import PostForm
# from .models import Post

User = get_user_model()


class PostModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        """Runs ONCE per class; objects are shared read-only across tests."""
        cls.user = User.objects.create_user("alice", password="pw12345")
        cls.post = Post.objects.create(
            title="Hello", body="First post", author=cls.user, published=True
        )

    def test_str(self):
        self.assertEqual(str(self.post), "Hello")

    def test_get_absolute_url(self):
        self.assertEqual(
            self.post.get_absolute_url(),
            reverse("blog:post_detail", kwargs={"pk": self.post.pk}),
        )

    def test_default_ordering_newest_first(self):
        newer = Post.objects.create(title="Newer", author=self.user, published=True)
        self.assertEqual(list(Post.objects.all())[0], newer)


class PostViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("alice", password="pw12345")
        cls.post = Post.objects.create(
            title="Hello", body="Body text", author=cls.user, published=True
        )
        cls.draft = Post.objects.create(
            title="Secret draft", author=cls.user, published=False
        )

    def test_list_shows_published_only(self):
        response = self.client.get(reverse("blog:post_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hello")
        self.assertNotContains(response, "Secret draft")
        self.assertTemplateUsed(response, "blog/post_list.html")

    def test_detail_404_for_draft(self):
        response = self.client.get(
            reverse("blog:post_detail", kwargs={"pk": self.draft.pk})
        )
        self.assertEqual(response.status_code, 404)

    def test_create_requires_login(self):
        url = reverse("blog:post_create")
        response = self.client.get(url)
        self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_logged_in_user_can_create_post(self):
        self.client.login(username="alice", password="pw12345")
        response = self.client.post(
            reverse("blog:post_create"),
            {"title": "New post", "body": "Some text", "published": True},
        )
        post = Post.objects.get(title="New post")
        self.assertEqual(post.author, self.user)
        self.assertRedirects(response, post.get_absolute_url())

    def test_other_user_cannot_edit(self):
        User.objects.create_user("bob", password="pw12345")
        self.client.login(username="bob", password="pw12345")
        response = self.client.get(
            reverse("blog:post_update", kwargs={"pk": self.post.pk})
        )
        self.assertEqual(response.status_code, 403)


class PostFormTests(TestCase):
    def test_valid_data(self):
        form = PostForm(data={"title": "Real title", "body": "text"})
        self.assertTrue(form.is_valid())

    def test_rejects_untitled(self):
        form = PostForm(data={"title": "untitled", "body": "text"})
        self.assertFalse(form.is_valid())
        self.assertIn("title", form.errors)
