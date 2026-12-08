"""
ASGI config for the blogsite project.

Exposes the ASGI callable as a module-level variable named ``application``.
Used by async servers (uvicorn, daphne).
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "blogsite.settings")

application = get_asgi_application()
