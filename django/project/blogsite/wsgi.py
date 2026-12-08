"""
WSGI config for the blogsite project.

Exposes the WSGI callable as a module-level variable named ``application``.
Used by sync servers (gunicorn) in deployment — see module 10.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "blogsite.settings")

application = get_wsgi_application()
