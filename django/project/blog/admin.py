from django.contrib import admin

from .models import Comment, Post, Tag


class CommentInline(admin.TabularInline):
    """Edit a post's comments on the post page (module 03)."""

    model = Comment
    extra = 0
    readonly_fields = ("created_at",)


@admin.action(description="Publish selected posts")
def make_published(modeladmin, request, queryset):
    queryset.update(published=True)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "published", "created_at", "comment_count")
    list_filter = ("published", "created_at", "author")
    search_fields = ("title", "body", "author__username")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    list_select_related = ("author",)   # no N+1 on the author column
    readonly_fields = ("created_at", "updated_at")
    filter_horizontal = ("tags",)
    inlines = [CommentInline]
    actions = [make_published]

    @admin.display(description="Comments")
    def comment_count(self, obj):
        return obj.comments.count()


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("post", "author", "created_at")
    list_filter = ("created_at",)
    search_fields = ("body", "author__username")
    list_select_related = ("post", "author")


admin.site.site_header = "Blogsite administration"
admin.site.site_title = "Blogsite admin"
