from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from builder.models import Education, Experience, Resume, Skill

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

    def test_profile_shows_current_user_data(self):
        user = User.objects.create_user(
            username="carol",
            email="carol@example.com",
            first_name="Керол",
            last_name="Коваленко",
            password="StrongPass123",
        )
        User.objects.create_user(
            username="dave", email="dave@example.com", password="StrongPass123"
        )
        self.client.force_login(user)

        response = self.client.get(reverse("custom_auth:profile"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "carol")
        self.assertContains(response, "carol@example.com")
        self.assertContains(response, "Керол Коваленко")
        self.assertNotContains(response, "dave@example.com")
        self.assertNotContains(response, reverse("admin:index"))

    def test_profile_shows_admin_link_only_for_staff(self):
        staff = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="StrongPass123",
            is_staff=True,
        )
        self.client.force_login(staff)

        response = self.client.get(reverse("custom_auth:profile"))

        self.assertContains(response, reverse("admin:index"))

    def test_protected_pages_redirect_anonymous_users_to_login(self):
        user = User.objects.create_user(
            username="owner", email="owner@example.com", password="StrongPass123"
        )
        resume = Resume.objects.create(
            user=user,
            title="Резюме",
            full_name="Іван Петренко",
            profession="Python-розробник",
        )
        experience = Experience.objects.create(
            resume=resume, company="Acme", position="Розробник"
        )
        education = Education.objects.create(
            resume=resume,
            institution="Університет",
            degree="Бакалавр",
            field_of_study="Інженерія програмного забезпечення",
        )
        skill = Skill.objects.create(resume=resume, name="Python", level="Високий")

        protected_urls = [
            reverse("custom_auth:profile"),
            reverse("builder:dashboard"),
            reverse("builder:resume_list"),
            reverse("builder:resume_create"),
            reverse("builder:resume_detail", kwargs={"pk": resume.pk}),
            reverse("builder:resume_update", kwargs={"pk": resume.pk}),
            reverse("builder:resume_delete", kwargs={"pk": resume.pk}),
            reverse("builder:experience_create", kwargs={"resume_pk": resume.pk}),
            reverse("builder:experience_update", kwargs={"pk": experience.pk}),
            reverse("builder:experience_delete", kwargs={"pk": experience.pk}),
            reverse("builder:education_create", kwargs={"resume_pk": resume.pk}),
            reverse("builder:education_update", kwargs={"pk": education.pk}),
            reverse("builder:education_delete", kwargs={"pk": education.pk}),
            reverse("builder:skill_create", kwargs={"resume_pk": resume.pk}),
            reverse("builder:skill_update", kwargs={"pk": skill.pk}),
            reverse("builder:skill_delete", kwargs={"pk": skill.pk}),
        ]
        login_url = reverse("custom_auth:login")

        for url in protected_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(response, f"{login_url}?next={url}")

    def test_anonymous_post_cannot_delete_resume(self):
        user = User.objects.create_user(
            username="owner", email="owner@example.com", password="StrongPass123"
        )
        resume = Resume.objects.create(
            user=user,
            title="Резюме",
            full_name="Іван Петренко",
            profession="Python-розробник",
        )

        response = self.client.post(
            reverse("builder:resume_delete", kwargs={"pk": resume.pk})
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(Resume.objects.filter(pk=resume.pk).exists())
