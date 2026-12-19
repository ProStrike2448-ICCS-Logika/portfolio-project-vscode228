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

    def test_register_rejects_duplicate_email_with_different_case(self):
        User.objects.create_user(
            username="existing", email="same@example.com", password="StrongPass123"
        )

        response = self.client.post(
            reverse("custom_auth:register"),
            {
                "username": "another",
                "email": "Same@Example.com",
                "password1": "StrongPass123",
                "password2": "StrongPass123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["form"].errors)
        self.assertContains(response, "вже існує")
        self.assertEqual(
            User.objects.filter(email__iexact="same@example.com").count(), 1
        )

    def test_register_page_renders_form(self):
        response = self.client.get(reverse("custom_auth:register"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lang="uk"')
        self.assertContains(response, "Створити обліковий запис")
        self.assertEqual(
            set(response.context["form"].fields),
            {
                "username",
                "email",
                "first_name",
                "last_name",
                "password1",
                "password2",
            },
        )

    def test_register_normalizes_email_to_lowercase(self):
        response = self.client.post(
            reverse("custom_auth:register"),
            {
                "username": "newuser",
                "email": "New.User@Example.COM",
                "password1": "StrongPass123",
                "password2": "StrongPass123",
            },
        )

        self.assertRedirects(response, reverse("custom_auth:profile"))
        user = User.objects.get(username="newuser")
        self.assertEqual(user.email, "new.user@example.com")

    def test_register_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("custom_auth:register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "password1": "StrongPass123",
                "password2": "OtherPass123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("password2", response.context["form"].errors)
        self.assertFalse(User.objects.filter(username="newuser").exists())

    def test_register_accepts_any_password(self):
        response = self.client.post(
            reverse("custom_auth:register"),
            {
                "username": "shortpass",
                "email": "short@example.com",
                "password1": "1",
                "password2": "1",
            },
        )

        self.assertRedirects(response, reverse("custom_auth:profile"))
        user = User.objects.get(username="shortpass")
        self.assertTrue(user.check_password("1"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_register_redirects_authenticated_user(self):
        user = User.objects.create_user(
            username="logged", email="logged@example.com", password="StrongPass123"
        )
        self.client.force_login(user)

        response = self.client.get(reverse("custom_auth:register"))

        self.assertRedirects(response, reverse("custom_auth:profile"))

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

    def test_login_page_renders_form(self):
        response = self.client.get(reverse("custom_auth:login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lang="uk"')
        self.assertContains(response, 'name="username"')
        self.assertContains(response, 'name="password"')
        self.assertContains(response, "Увійти")

    def test_login_with_invalid_password_shows_error(self):
        User.objects.create_user(
            username="alice", email="alice@example.com", password="StrongPass123"
        )

        response = self.client.post(
            reverse("custom_auth:login"),
            {"username": "alice", "password": "wrong-password"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_redirects_authenticated_user(self):
        user = User.objects.create_user(
            username="alice", email="alice@example.com", password="StrongPass123"
        )
        self.client.force_login(user)

        response = self.client.get(reverse("custom_auth:login"))

        self.assertRedirects(response, reverse("custom_auth:profile"))

    def test_login_respects_next_parameter(self):
        User.objects.create_user(
            username="alice", email="alice@example.com", password="StrongPass123"
        )
        next_url = reverse("builder:resume_list")
        login_url = reverse("custom_auth:login")

        response = self.client.post(
            f"{login_url}?next={next_url}",
            {"username": "alice", "password": "StrongPass123"},
        )

        self.assertRedirects(response, next_url)
        self.assertIn("_auth_user_id", self.client.session)

    def test_login_ignores_external_next_parameter(self):
        User.objects.create_user(
            username="alice", email="alice@example.com", password="StrongPass123"
        )
        login_url = reverse("custom_auth:login")

        response = self.client.post(
            f"{login_url}?next=https://evil.example.com/",
            {"username": "alice", "password": "StrongPass123"},
        )

        self.assertRedirects(response, reverse("custom_auth:profile"))

    def test_logout_requires_post(self):
        user = User.objects.create_user(
            username="bob", email="bob@example.com", password="StrongPass123"
        )
        self.client.force_login(user)

        response = self.client.get(reverse("custom_auth:logout"))

        self.assertEqual(response.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)

    def test_header_shows_logout_form_for_authenticated_user(self):
        user = User.objects.create_user(
            username="carol", email="carol@example.com", password="StrongPass123"
        )
        self.client.force_login(user)

        response = self.client.get(reverse("custom_auth:profile"))
        logout_url = reverse("custom_auth:logout")

        self.assertContains(response, f'action="{logout_url}"')
        self.assertContains(response, "Вийти")

    def test_header_shows_auth_links_for_anonymous_user(self):
        response = self.client.get(reverse("custom_auth:login"))
        register_url = reverse("custom_auth:register")
        logout_url = reverse("custom_auth:logout")

        self.assertContains(response, f'href="{register_url}"')
        self.assertNotContains(response, logout_url)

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
