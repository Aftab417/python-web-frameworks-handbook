"""Annotated example admin configuration.

NOTE: This file belongs at  <yourapp>/admin.py  inside a Django app listed in
INSTALLED_APPS. It assumes the Post/Tag/Comment models from module 02.
"""

from django.contrib import admin

# from .models import Comment, Post, Tag


class CommentInline(admin.TabularInline):
    """Edit a post's comments directly on the post's admin page."""

    model = Comment
    extra = 0                          # no blank "add another" rows by default
    readonly_fields = ("created_at",)


@admin.action(description="Publish selected posts")
def make_published(modeladmin, request, queryset):
    queryset.update(published=True)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    # --- change list (the table of all posts) ---------------------------
    list_display = ("title", "author", "published", "created_at", "comment_count")
    list_filter = ("published", "created_at", "author")
    search_fields = ("title", "body", "author__username")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    list_editable = ("published",)     # toggle directly in the list
    list_select_related = ("author",)  # avoid one query per row for the author column

    # --- edit form ------------------------------------------------------
    readonly_fields = ("created_at", "updated_at")
    filter_horizontal = ("tags",)      # nicer ManyToMany picker
    inlines = [CommentInline]
    actions = [make_published]

    @admin.display(description="Comments")
    def comment_count(self, obj):
        return obj.comments.count()

    def save_model(self, request, obj, form, change):
        """Auto-assign the author on first save."""
        if not change:
            obj.author = request.user
        super().save_model(request, obj, form, change)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    search_fields = ("name",)          # also enables autocomplete_fields elsewhere


# Rebrand the admin header/title in one line each.
admin.site.site_header = "Blog administration"
admin.site.site_title = "Blog admin"
