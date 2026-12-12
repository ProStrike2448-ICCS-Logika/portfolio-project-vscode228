from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AuthViewsTests(TestCase):
    def test_register_creates_user_and_authenticates(self):
        response = self.client.post(
            reverse("custom_auth:register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "first_name": "New",
                "last_name": "User",
                "password1": "StrongPass123",
                "password2": "StrongPass123",
            },
        )

        self.assertRedirects(response, "/accounts/profile/")
        user = User.objects.get(username="newuser")
        self.assertEqual(user.email, "new@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_register_rejects_duplicate_email(self):
        User.objects.create_user(
            username="existing", email="same@example.com", password="StrongPass123"
        )

        response = self.client.post(
            reverse("custom_auth:register"),
            {
                "username": "another",
                "email": "same@example.com",
                "password1": "StrongPass123",
                "password2": "StrongPass123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["form"].errors)

    def test_login_authenticates_user(self):
        User.objects.create_user(
            username="alice", email="alice@example.com", password="StrongPass123"
        )

        response = self.client.post(
            reverse("custom_auth:login"),
            {"username": "alice", "password": "StrongPass123"},
        )

        self.assertRedirects(response, "/accounts/profile/")
        self.assertIn("_auth_user_id", self.client.session)

    def test_logout_ends_session(self):
        user = User.objects.create_user(
            username="bob", email="bob@example.com", password="StrongPass123"
        )
        self.client.force_login(user)

        response = self.client.post(reverse("custom_auth:logout"))

        self.assertRedirects(response, reverse("custom_auth:login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_profile_requires_login(self):
        response = self.client.get(reverse("custom_auth:profile"))

        expected = f"{reverse('custom_auth:login')}?next={reverse('custom_auth:profile')}"
        self.assertRedirects(response, expected)

    def test_auth_pages_are_in_ukrainian(self):
        login_page = self.client.get(reverse("custom_auth:login"))
        self.assertContains(login_page, 'lang="uk"')
        self.assertContains(login_page, "Вхід")
        self.assertContains(login_page, "Увійти")

        register_page = self.client.get(reverse("custom_auth:register"))
        self.assertContains(register_page, "Реєстрація")
        self.assertContains(register_page, "Створити обліковий запис")
