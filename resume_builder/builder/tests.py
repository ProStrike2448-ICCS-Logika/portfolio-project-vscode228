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


class ResumeCrudTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="StrongPass123",
        )
        self.other = User.objects.create_user(
            username="other",
            email="other@example.com",
            password="StrongPass123",
        )
        self.client.force_login(self.user)

    def create_resume(self, user=None, title="Моє резюме"):
        return Resume.objects.create(
            user=user or self.user,
            title=title,
            full_name="Іван Петренко",
            profession="Python-розробник",
        )

    def test_create_resume_assigns_current_user(self):
        response = self.client.post(
            reverse("builder:resume_create"),
            {
                "title": "Нове резюме",
                "full_name": "Іван Петренко",
                "profession": "Python-розробник",
                "phone": "",
                "email": "",
            },
        )

        resume = Resume.objects.get(title="Нове резюме")
        self.assertEqual(resume.user, self.user)
        self.assertRedirects(response, resume.get_absolute_url())

    def test_list_shows_only_own_resumes(self):
        self.create_resume(title="Моє резюме")
        self.create_resume(user=self.other, title="Чуже резюме")

        response = self.client.get(reverse("builder:resume_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Моє резюме")
        self.assertNotContains(response, "Чуже резюме")

    def test_detail_of_foreign_resume_returns_404(self):
        resume = self.create_resume(user=self.other, title="Чуже резюме")

        response = self.client.get(
            reverse("builder:resume_detail", kwargs={"pk": resume.pk})
        )

        self.assertEqual(response.status_code, 404)

    def test_update_own_resume(self):
        resume = self.create_resume(title="Стара назва")

        response = self.client.post(
            reverse("builder:resume_update", kwargs={"pk": resume.pk}),
            {
                "title": "Нова назва",
                "full_name": "Іван Петренко",
                "profession": "Python-розробник",
                "phone": "",
                "email": "",
            },
        )

        resume.refresh_from_db()
        self.assertEqual(resume.title, "Нова назва")
        self.assertRedirects(response, resume.get_absolute_url())

    def test_delete_own_resume(self):
        resume = self.create_resume()

        response = self.client.post(
            reverse("builder:resume_delete", kwargs={"pk": resume.pk})
        )

        self.assertFalse(Resume.objects.filter(pk=resume.pk).exists())
        self.assertRedirects(response, reverse("builder:resume_list"))

    def test_add_experience_to_own_resume(self):
        resume = self.create_resume()

        response = self.client.post(
            reverse("builder:experience_create", kwargs={"resume_pk": resume.pk}),
            {
                "company": "Acme",
                "position": "Розробник",
                "description": "",
                "period": "",
            },
        )

        self.assertEqual(resume.experiences.count(), 1)
        self.assertRedirects(response, resume.get_absolute_url())

    def test_cannot_add_experience_to_foreign_resume(self):
        resume = self.create_resume(user=self.other, title="Чуже резюме")

        response = self.client.post(
            reverse("builder:experience_create", kwargs={"resume_pk": resume.pk}),
            {
                "company": "Acme",
                "position": "Розробник",
                "description": "",
                "period": "",
            },
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Experience.objects.count(), 0)

    def test_delete_experience_returns_to_resume(self):
        resume = self.create_resume()
        experience = Experience.objects.create(
            resume=resume, company="Acme", position="Розробник"
        )

        response = self.client.post(
            reverse("builder:experience_delete", kwargs={"pk": experience.pk})
        )

        self.assertFalse(Experience.objects.filter(pk=experience.pk).exists())
        self.assertRedirects(response, resume.get_absolute_url())
