from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
        )
        labels = {
            "username": "Логін",
            "email": "Електронна пошта",
            "first_name": "Ім'я",
            "last_name": "Прізвище",
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if CustomUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Користувач з такою електронною поштою вже існує."
            )
        return email
