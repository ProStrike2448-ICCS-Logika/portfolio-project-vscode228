from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Education, Experience, Resume, Skill

User = get_user_model()


class IndexViewTests(TestCase):
    def test_root_returns_404(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 404)


class DashboardViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="tester",
            email="tester@example.com",
            password="StrongPass123",
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("builder:dashboard"))

        self.assertRedirects(
            response, f"/accounts/login/?next={reverse('builder:dashboard')}"
        )

    def test_dashboard_shows_users_resumes_and_stats(self):
        resume = Resume.objects.create(
            user=self.user,
            title="Моє резюме",
            full_name="Тестовий Користувач",
            profession="Python-розробник",
        )
        Experience.objects.create(
            resume=resume, company="Acme", position="Розробник"
        )
        Education.objects.create(
            resume=resume,
            institution="Університет",
            degree="Бакалавр",
            field_of_study="Інженерія програмного забезпечення",
        )
        Skill.objects.create(resume=resume, name="Python", level="Високий")

        self.client.force_login(self.user)
        response = self.client.get(reverse("builder:dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["resume_count"], 1)
        self.assertEqual(response.context["experience_count"], 1)
        self.assertEqual(response.context["education_count"], 1)
        self.assertEqual(response.context["skill_count"], 1)
        self.assertContains(response, "Моє резюме")
        self.assertContains(response, "Python-розробник")

    def test_dashboard_does_not_show_other_users_resumes(self):
        other = User.objects.create_user(
            username="other",
            email="other@example.com",
            password="StrongPass123",
        )
        Resume.objects.create(
            user=other,
            title="Чуже резюме",
            full_name="Інший Користувач",
            profession="Дизайнер",
        )

        self.client.force_login(self.user)
        response = self.client.get(reverse("builder:dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["resume_count"], 0)
        self.assertNotContains(response, "Чуже резюме")
