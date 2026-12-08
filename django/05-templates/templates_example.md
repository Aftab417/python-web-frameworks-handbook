# Template examples

These files live inside a Django project (paths shown per block). They are
collected in one markdown file here because templates are only meaningful in a
project's template search path — see the runnable versions in `../project/templates/`.

## `templates/base.html` — the site skeleton

```django
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}My Blog{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'css/style.css' %}">
</head>
<body>
  <nav>
    <a href="{% url 'blog:post_list' %}">Home</a>
    {% if user.is_authenticated %}
      <span>Hi, {{ user.username }}</span>
      <form action="{% url 'logout' %}" method="post" style="display:inline">
        {% csrf_token %}<button type="submit">Log out</button>
      </form>
    {% else %}
      <a href="{% url 'login' %}">Log in</a>
    {% endif %}
  </nav>

  <main>
    {% block content %}{% endblock %}
  </main>

  <footer>&copy; {% now "Y" %} My Blog</footer>
</body>
</html>
```

## `blog/templates/blog/post_list.html` — a child template

```django
{% extends "base.html" %}

{% block title %}Posts — {{ block.super }}{% endblock %}

{% block content %}
  <h1>Latest posts</h1>
  <ul>
    {% for post in posts %}
      {% include "blog/_post_card.html" with post=post %}
    {% empty %}
      <li>No posts yet.</li>
    {% endfor %}
  </ul>
{% endblock %}
```

## `blog/templates/blog/_post_card.html` — a reusable partial

```django
<li class="post-card">
  <a href="{% url 'blog:post_detail' post.pk %}">{{ post.title }}</a>
  <small>
    by {{ post.author.username }} on {{ post.created_at|date:"M j, Y" }}
    — {{ post.comments.count }} comment{{ post.comments.count|pluralize }}
  </small>
  <p>{{ post.body|truncatewords:30 }}</p>
</li>
```

## `blog/templates/blog/post_detail.html`

```django
{% extends "base.html" %}

{% block title %}{{ post.title }} — {{ block.super }}{% endblock %}

{% block content %}
  <article>
    <h1>{{ post.title }}</h1>
    <p><small>by {{ post.author.username }}, {{ post.created_at|date:"F j, Y" }}</small></p>
    {{ post.body|linebreaks }}

    {% if post.tags.all %}
      <p>Tags:
        {% for tag in post.tags.all %}<span class="tag">{{ tag.name }}</span>{% endfor %}
      </p>
    {% endif %}
  </article>
{% endblock %}
```

## Points to notice

- `{% load static %}` appears in `base.html` because *that file* uses `{% static %}`; a child using `{% static %}` would need its own `{% load static %}` — loads are not inherited.
- `{% extends %}` is the first tag in every child.
- The partial starts with `_` by convention and receives explicit context via `with`.
- Logout is a POST form, not a link — Django 5 removed GET logout.
