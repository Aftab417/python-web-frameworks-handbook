"""DRF end-to-end: serializer, all three view styles, permission, router.

NOTE: Blocks belong in the indicated files inside a Django app, with
`rest_framework` in INSTALLED_APPS. Assumes the Post model from module 02.
Not standalone-runnable.
"""

# ---------------------------------------------------------------------------
# blog/serializers.py
# ---------------------------------------------------------------------------
from rest_framework import serializers

# from .models import Post


class PostSerializer(serializers.ModelSerializer):
    # Display the username; never writable from the client.
    author = serializers.ReadOnlyField(source="author.username")

    class Meta:
        model = Post
        fields = ["id", "title", "body", "author", "published", "created_at"]
        read_only_fields = ["created_at"]

    def validate_title(self, value):
        """Same idea as a form's clean_<field>."""
        if value.strip().lower() == "untitled":
            raise serializers.ValidationError("Give the post a real title.")
        return value


# ---------------------------------------------------------------------------
# blog/permissions.py — object-level permission
# ---------------------------------------------------------------------------
from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAuthorOrReadOnly(BasePermission):
    """Anyone may read; only the author may modify."""

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:  # GET, HEAD, OPTIONS
            return True
        return obj.author == request.user


# ---------------------------------------------------------------------------
# blog/api_views.py — RUNG 1: APIView (maximum control)
# ---------------------------------------------------------------------------
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView


class PostListAPI(APIView):
    def get(self, request):
        posts = Post.objects.filter(published=True).select_related("author")
        return Response(PostSerializer(posts, many=True).data)

    def post(self, request):
        serializer = PostSerializer(data=request.data)   # request.data, NOT request.POST
        serializer.is_valid(raise_exception=True)        # invalid -> automatic 400
        serializer.save(author=request.user)             # inject request-derived data
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# ---------------------------------------------------------------------------
# RUNG 2: generic views (pre-built CRUD patterns)
# ---------------------------------------------------------------------------
from rest_framework import generics
from rest_framework.permissions import IsAuthenticatedOrReadOnly


class PostListCreate(generics.ListCreateAPIView):
    queryset = Post.objects.filter(published=True).select_related("author")
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.select_related("author")
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]


# ---------------------------------------------------------------------------
# RUNG 3: ViewSet + router (full resource, zero URL wiring)
# ---------------------------------------------------------------------------
from rest_framework import viewsets
from rest_framework.decorators import action


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related("author")
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        """Custom endpoint: POST /api/posts/<pk>/publish/"""
        post = self.get_object()          # runs object permissions too
        post.published = True
        post.save()
        return Response({"status": "published"})


# ---------------------------------------------------------------------------
# mysite/urls.py — router wiring + browsable-API login
# ---------------------------------------------------------------------------
from django.urls import include, path
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register("posts", PostViewSet, basename="post")

urlpatterns = [
    path("api/", include(router.urls)),
    path("api-auth/", include("rest_framework.urls")),  # login for the browsable API
]


# ---------------------------------------------------------------------------
# settings.py — project-wide DRF defaults
# ---------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10,
}
