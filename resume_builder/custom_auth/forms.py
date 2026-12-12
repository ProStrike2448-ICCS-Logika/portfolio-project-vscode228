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
