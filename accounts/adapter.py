from allauth.account.adapter import DefaultAccountAdapter
from allauth.account import app_settings as allauth_settings
from allauth.account.utils import user_email, user_field
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _
from django.contrib.auth import get_user_model


class CustomAccountAdapter(DefaultAccountAdapter):
    def clean_email(self, email):
        email = super().clean_email(email)
        if allauth_settings.UNIQUE_EMAIL:
            User = get_user_model()
            if email and User.objects.filter(email__iexact=email).exists():
                raise ValidationError(_("이미 존재하는 이메일입니다."))
        return email


