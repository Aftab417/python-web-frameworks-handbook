from django import forms

from .models import Comment, Post


class PostForm(forms.ModelForm):
    """Create/edit a post (module 06). The author is set in the view."""

    class Meta:
        model = Post
        fields = ["title", "body", "tags", "published"]  # explicit — never "__all__"
        widgets = {
            "body": forms.Textarea(attrs={"rows": 12}),
            "tags": forms.CheckboxSelectMultiple,
        }
        help_texts = {
            "tags": "Manage available tags in the admin.",
        }

    def clean_title(self):
        title = self.cleaned_data["title"]
        if title.strip().lower() == "untitled":
            raise forms.ValidationError("Give the post a real title.")
        return title

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("published") and not (cleaned.get("body") or "").strip():
            self.add_error("body", "You can't publish an empty post.")
        return cleaned


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Write a comment..."}
            ),
        }
        labels = {"body": ""}
