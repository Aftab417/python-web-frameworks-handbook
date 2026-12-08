"""Annotated forms and the canonical form-handling view.

NOTE: The form classes belong at  <yourapp>/forms.py  and the view at
<yourapp>/views.py  inside a Django app. Assumes the Post model from module 02.
Not standalone-runnable.
"""

from django import forms
from django.shortcuts import get_object_or_404, redirect, render

# from .models import Post


# ---------------------------------------------------------------------------
# A plain Form — for data that is not a model row
# ---------------------------------------------------------------------------
class ContactForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    message = forms.CharField(widget=forms.Textarea(attrs={"rows": 6}))

    def clean_message(self):
        msg = self.cleaned_data["message"]
        if len(msg.split()) < 3:
            raise forms.ValidationError("Please write at least a few words.")
        return msg  # ALWAYS return the cleaned value


# ---------------------------------------------------------------------------
# A ModelForm — generated from the model, saves to the DB
# ---------------------------------------------------------------------------
class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        # Explicit field list — never "__all__" (silently exposes future fields)
        fields = ["title", "body", "tags", "published"]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 10}),
            "tags": forms.CheckboxSelectMultiple,
        }

    def clean_title(self):
        """Field-level custom validation."""
        title = self.cleaned_data["title"]
        if title.strip().lower() == "untitled":
            raise forms.ValidationError("Give the post a real title.")
        return title

    def clean(self):
        """Cross-field validation. Use .get() — invalid fields are absent."""
        cleaned = super().clean()
        if cleaned.get("published") and not cleaned.get("body"):
            self.add_error("body", "You can't publish an empty post.")
        return cleaned


# ---------------------------------------------------------------------------
# The canonical create view (memorize this shape)
# ---------------------------------------------------------------------------
def post_create(request):
    if request.method == "POST":
        form = PostForm(request.POST)              # bound form
        if form.is_valid():
            post = form.save(commit=False)         # instance not yet in DB
            post.author = request.user             # fill fields the form omits
            post.save()
            form.save_m2m()                        # required after commit=False
            return redirect(post)                  # Post/Redirect/Get
        # invalid: fall through and re-render the SAME bound form with errors
    else:
        form = PostForm()                          # unbound form for GET
    return render(request, "blog/post_form.html", {"form": form})


# ---------------------------------------------------------------------------
# The edit view — identical shape plus instance=
# ---------------------------------------------------------------------------
def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()                            # no commit=False needed here
            return redirect(post)
    else:
        form = PostForm(instance=post)             # pre-filled with current values
    return render(request, "blog/post_form.html", {"form": form})


# Matching template (blog/templates/blog/post_form.html):
#
#   <form method="post" novalidate>
#     {% csrf_token %}
#     {{ form.non_field_errors }}
#     {{ form.as_p }}
#     <button type="submit">Save</button>
#   </form>
