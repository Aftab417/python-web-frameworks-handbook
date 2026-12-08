# 09 — Django REST Framework

## What it is

Django REST Framework (DRF) is *the* third-party toolkit for building JSON APIs on top of Django. It adds serializers (model ⇄ JSON), API-flavored views, routers, authentication/permission plumbing, pagination, throttling, and a **browsable API** — an HTML interface for exploring your endpoints.

## Why it matters

Classic Django renders HTML; modern frontends (React, mobile apps) consume JSON. You *can* hand-roll `JsonResponse` views, but you'd be rebuilding validation, content negotiation, auth, and pagination. DRF is the standard answer — it's to APIs what the admin is to back-offices.

## Install

```bash
pip install djangorestframework
```

```python
# settings.py
INSTALLED_APPS = [
    ...,
    "rest_framework",
]
```

## Serializers

A serializer is DRF's form: it converts model instances → primitive dicts (→ JSON) and validates incoming data → instances.

```python
# blog/serializers.py
from rest_framework import serializers
from .models import Post

class PostSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source="author.username")

    class Meta:
        model = Post
        fields = ["id", "title", "body", "author", "published", "created_at"]
        read_only_fields = ["created_at"]
```

`ModelSerializer` mirrors `ModelForm`: fields, validation, and `create()`/`update()` derived from the model. Validation hooks also mirror forms: `validate_<field>(self, value)` and `validate(self, data)`.

```python
s = PostSerializer(post)          # instance → s.data (dict)
s = PostSerializer(data=request.data)   # incoming → s.is_valid(); s.save()
s = PostSerializer(posts, many=True)    # a queryset
```

⚠️ Same rule as ModelForms: list `fields` explicitly, never `"__all__"`.

## Three levels of views

DRF offers a ladder of abstraction. Learn all three rungs; use the highest one that fits.

### 1. APIView — maximum control

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class PostListAPI(APIView):
    def get(self, request):
        posts = Post.objects.filter(published=True)
        return Response(PostSerializer(posts, many=True).data)

    def post(self, request):
        s = PostSerializer(data=request.data)
        s.is_valid(raise_exception=True)     # auto-400 with error details
        s.save(author=request.user)
        return Response(s.data, status=status.HTTP_201_CREATED)
```

Like a Django CBV but with `request.data` (parsed JSON/form), `Response` (content negotiation), and API-style exception handling.

### 2. Generic views — CRUD patterns pre-built

```python
from rest_framework import generics

class PostListCreate(generics.ListCreateAPIView):
    queryset = Post.objects.filter(published=True)
    serializer_class = PostSerializer

    def perform_create(self, serializer):        # form_valid's cousin
        serializer.save(author=self.request.user)

class PostDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
```

Two classes = full CRUD. These mirror Django's generic CBVs exactly in spirit.

### 3. ViewSets + routers — full resources, zero URL wiring

```python
from rest_framework import viewsets

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
```

```python
# urls.py
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register("posts", PostViewSet, basename="post")

urlpatterns = [path("api/", include(router.urls))]
```

The router generates every route: `GET/POST /api/posts/`, `GET/PUT/PATCH/DELETE /api/posts/{id}/`, plus an API root index. Custom endpoints hang off `@action`:

```python
from rest_framework.decorators import action

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):         # POST /api/posts/3/publish/
        post = self.get_object()
        post.published = True
        post.save()
        return Response({"status": "published"})
```

**Which to choose?** ViewSet+router for standard resources (most of your API), generics when a resource only needs some verbs or unusual routing, APIView for things that aren't resources at all (a stats endpoint, a webhook). Same judgment call as CBV vs FBV.

## Authentication and permissions

Two separate axes — *who are you* vs *what may you do*:

```python
# settings.py — project-wide defaults
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",  # browsable API / same-site
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10,
}
```

Per-view overrides: `permission_classes = [IsAuthenticated]`. Built-ins: `AllowAny`, `IsAuthenticated`, `IsAdminUser`, `IsAuthenticatedOrReadOnly`. Object-level rules are tiny classes:

```python
from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAuthorOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.method in SAFE_METHODS or obj.author == request.user
```

For token auth beyond the built-in `TokenAuthentication`, the ecosystem standard for SPAs/mobile is JWT via `djangorestframework-simplejwt`.

## The browsable API

Visit any DRF endpoint in a browser and you get an HTML page: rendered JSON, forms for POST/PUT, a login link (add `path("api-auth/", include("rest_framework.urls"))` for session login/logout). It's living documentation and the fastest way to poke your API during development — a genuinely underrated learning tool.

## ⚠️ Gotchas

- Use `request.data`, not `request.POST` — `request.POST` doesn't contain JSON bodies.
- `serializer.save(author=request.user)` passes extra fields into `create()` — the standard way to inject request-derived data.
- SessionAuthentication enforces CSRF: JS clients on the same site must send the CSRF token; pure token/JWT clients are exempt.
- N+1 applies doubly to APIs: a serializer touching `author.username` for 100 posts is 101 queries — `select_related` in `get_queryset`.
- Router `basename` is required when the ViewSet has no `queryset` attribute (e.g., dynamic `get_queryset` only).

## Best practices

- Set project-wide defaults in `REST_FRAMEWORK`, override per-view sparingly.
- Version your API paths (`/api/v1/`) from day one — it's free now, painful later.
- Keep serializers explicit; make write-controlled fields `read_only`.
- Paginate every list endpoint before someone loads 50,000 rows.

See `drf_example.py` in this folder for serializers, all three view styles, a custom permission, and router wiring together.

## Try it

1. Install DRF and build `PostSerializer` (author as read-only username).
2. Implement posts as an `APIView` pair, then as generics, then as a `ModelViewSet` + router — same API three ways. Feel where each rung earns its keep.
3. Add `IsAuthorOrReadOnly` and verify with the browsable API that anonymous users can read but not write, and only authors can edit.
4. Break it: request 100 posts and count queries, then fix with `select_related("author")`.
