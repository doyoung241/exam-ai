"""
WSGI config for exam_ai project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

# 프로덕션 환경에서는 settings_production 사용
if os.environ.get('DJANGO_ENV') == 'production':
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "exam_ai.settings_production")
else:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "exam_ai.settings")

application = get_wsgi_application()
