"""ORM query tour.

NOTE: These snippets assume the models from models_example.py and a working
Django project. Run them inside `python manage.py shell` (or a view/test) —
not as a standalone script.
"""

from django.contrib.auth.models import User
from django.db.models import Count, Q

# from blog.models import Post, Tag, Comment   # adjust to your app name


def create_examples():
    alice = User.objects.create_user("alice", password="pass12345")

    post = Post.objects.create(title="Hello Django", body="First!", author=alice,
                               published=True)

    django_tag, _ = Tag.objects.get_or_create(name="django")
    post.tags.add(django_tag)          # ManyToMany: add / remove / set / clear

    # update + save
    post.title = "Hello Django 5"
    post.save()


def read_examples(alice):
    # --- basic retrieval -------------------------------------------------
    Post.objects.all()                              # QuerySet of everything
    Post.objects.get(pk=1)                          # one instance, or raises
    Post.objects.filter(published=True)             # WHERE published
    Post.objects.exclude(author=alice)              # WHERE NOT
    Post.objects.filter(published=True).count()
    Post.objects.order_by("-created_at").first()    # newest, or None

    # --- field lookups ---------------------------------------------------
    Post.objects.filter(title__icontains="django")  # case-insensitive contains
    Post.objects.filter(created_at__year=2026)
    Post.objects.filter(author__username="alice")   # JOIN across the FK

    # --- Q objects: OR / NOT ---------------------------------------------
    Post.objects.filter(
        Q(title__icontains="django") | Q(body__icontains="django")
    )
    Post.objects.filter(Q(published=True) & ~Q(author=alice))

    # --- laziness: no SQL runs until iteration ---------------------------
    qs = Post.objects.filter(published=True)   # no query yet
    qs = qs.order_by("-created_at")            # still no query
    list(qs)                                   # query runs HERE

    # --- aggregation -----------------------------------------------------
    Post.objects.aggregate(total=Count("id"))            # {'total': 3}
    Tag.objects.annotate(n_posts=Count("posts"))         # each tag gets .n_posts

    # --- avoiding N+1 ----------------------------------------------------
    # BAD: 1 query for posts + 1 per post for author
    for post in Post.objects.all():
        _ = post.author.username

    # GOOD: to-one relation -> select_related (single JOINed query)
    for post in Post.objects.select_related("author"):
        _ = post.author.username

    # GOOD: to-many relation -> prefetch_related (2 queries total)
    for post in Post.objects.prefetch_related("tags"):
        _ = [t.name for t in post.tags.all()]

    # --- reverse accessors (thanks to related_name) ----------------------
    alice.posts.all()                       # posts written by alice
    Tag.objects.get(name="django").posts.all()


def write_examples():
    # Bulk update: one UPDATE statement, but skips save()/signals
    Post.objects.filter(published=False).update(published=True)

    # Delete: returns (count, {model: count})
    Post.objects.filter(title__startswith="Draft").delete()

    # get_or_create avoids duplicate-row races in simple cases
    tag, created = Tag.objects.get_or_create(name="python")
