# 06 — Forms

## What it is

Django's forms framework handles the full lifecycle of HTML forms: rendering fields, parsing submitted data, **validating** it, reporting errors back to the user, and (with `ModelForm`) saving straight to the database.

## Why it matters

Hand-rolling form handling means hand-rolling validation, error display, re-rendering with user input preserved, and CSRF protection — and getting any of them wrong is either a bug or a security hole. Django forms make the correct pattern the easy pattern.

## Form vs ModelForm

```python
# blog/forms.py  (you create this file)
from django import forms
from .models import Post

class ContactForm(forms.Form):              # not tied to a model
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    message = forms.CharField(widget=forms.Textarea)

class PostForm(forms.ModelForm):            # generated FROM a model
    class Meta:
        model = Post
        fields = ["title", "body", "tags", "published"]   # explicit list, always
```

Use `Form` for things that aren't a database row (search, contact, login). Use `ModelForm` whenever the form creates/edits a model — it derives fields, labels, and validation from the model and gives you `.save()`.

⚠️ Never use `fields = "__all__"` on a ModelForm. When the model later grows a sensitive field (`is_approved`, `owner`), it silently becomes user-editable. Explicit lists are a security control.

## The request/response dance

The canonical view pattern — memorize this shape:

```python
from django.shortcuts import redirect, render

def post_create(request):
    if request.method == "POST":
        form = PostForm(request.POST)          # "bound" form: has data
        if form.is_valid():                    # runs ALL validation
            post = form.save(commit=False)     # don't hit the DB yet...
            post.author = request.user         # ...fill in what the form doesn't know
            post.save()
            form.save_m2m()                    # needed after commit=False if M2M fields exist
            return redirect(post)              # Post/Redirect/Get!
    else:
        form = PostForm()                      # "unbound": empty form for GET
    return render(request, "blog/post_form.html", {"form": form})
```

Key ideas:

- **Bound vs unbound**: a form constructed with data validates and shows errors; one without data just renders blank.
- **`is_valid()`** populates `form.cleaned_data` (properly typed Python values) and `form.errors`.
- **Post/Redirect/Get**: always redirect after a successful POST so browser refresh can't double-submit.
- **`commit=False`**: get the unsaved instance to set extra fields — but you then must call `save_m2m()` yourself, because M2M rows need the instance's pk.
- Editing uses `instance=`: `PostForm(request.POST, instance=post)`.

## Validation

Three layers, all triggered by `is_valid()`:

1. **Field-level, built in** — types, `required`, `max_length`, `EmailField` format, model validators.
2. **`clean_<fieldname>()`** — custom rules for one field:

```python
class PostForm(forms.ModelForm):
    def clean_title(self):
        title = self.cleaned_data["title"]
        if title.strip().lower() == "untitled":
            raise forms.ValidationError("Give the post a real title.")
        return title          # ⚠️ ALWAYS return the value
```

3. **`clean()`** — cross-field rules:

```python
    def clean(self):
        cleaned = super().clean()
        if cleaned.get("published") and not cleaned.get("body"):
            raise forms.ValidationError("You can't publish an empty post.")
        return cleaned
```

⚠️ In `clean()`, use `cleaned.get("field")` not `cleaned["field"]` — fields that failed earlier validation are absent. Errors raised in `clean()` become **non-field errors** (`{{ form.non_field_errors }}`); to attach one to a field use `self.add_error("body", "...")`.

## Rendering forms in templates

```django
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}                 {# quick: each field wrapped in <p> #}
  <button type="submit">Save</button>
</form>
```

`as_p` / `as_div` / `as_table` are fine to start. For real designs, render manually:

```django
<form method="post" novalidate>
  {% csrf_token %}
  {{ form.non_field_errors }}
  <div class="field">
    {{ form.title.label_tag }}
    {{ form.title }}
    {{ form.title.errors }}
  </div>
  ...
</form>
```

(Or use `django-crispy-forms` / `django-widget-tweaks` for CSS-framework integration.)

## CSRF

Every POST form must contain `{% csrf_token %}`. Django's `CsrfViewMiddleware` (on by default) rejects POSTs without a valid token with **403 Forbidden**. This blocks cross-site request forgery — another site tricking a logged-in user's browser into submitting your forms.

If you see a 403 on form submit, a missing `{% csrf_token %}` is the cause 95% of the time.

## Widgets

Widgets control the HTML rendered for a field — same data, different input:

```python
class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "body", "tags", "published"]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 10, "class": "editor"}),
            "tags": forms.CheckboxSelectMultiple,
        }
```

Common swaps: `Textarea` for long text, `CheckboxSelectMultiple`/`RadioSelect` for choices, `forms.DateInput(attrs={"type": "date"})` for a native date picker, `PasswordInput` to mask input. `attrs` is how you add CSS classes and HTML attributes.

## ⚠️ Gotchas

- Forgetting `method="post"` on the `<form>` tag: the data arrives in `request.GET`, `request.POST` is empty, and the form mysteriously "does nothing".
- Forgetting to *return* the value from `clean_<field>` sets the field to `None`.
- `form.save()` on an invalid form raises; only call it inside `if form.is_valid():`.
- File uploads need `PostForm(request.POST, request.FILES)` **and** `enctype="multipart/form-data"` on the tag.
- Re-rendering after failed validation is automatic *only* if you fall through to the same `render()` with the bound form — don't construct a fresh empty form in the error path.

## Best practices

- One `forms.py` per app; forms are the right home for input validation logic.
- Always Post/Redirect/Get on success.
- Add `novalidate` to the `<form>` while developing so you can test *server-side* validation instead of the browser's.
- Show `non_field_errors` — cross-field errors are invisible if you only render per-field errors.

See `forms_example.py` in this folder.

## Try it

1. Build `PostForm` with a `clean_title` rule and a `clean()` cross-field rule.
2. Write the create view with the canonical GET/POST shape, then an edit view using `instance=`.
3. Delete `{% csrf_token %}` from the template, submit, and read the 403 page — then put it back.
4. Submit invalid data and verify your input is preserved and errors show next to fields.
