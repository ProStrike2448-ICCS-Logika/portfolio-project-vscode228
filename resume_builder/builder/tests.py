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


class ResumeListPageTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="listuser",
            email="list@example.com",
            password="StrongPass123",
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title="Моє резюме",
            full_name="Іван Петренко",
            profession="Python-розробник",
        )
        self.client.force_login(self.user)

    def test_resume_list_access(self):
        res = self.client.get(reverse("builder:resume_list"))

        self.assertEqual(res.status_code, 200)
        self.assertTemplateUsed(res, "builder/resume_list.html")
        self.assertContains(res, "Моє резюме")

    def test_resume_list_ajax(self):
        res = self.client.get(
            reverse("builder:resume_list"), HTTP_X_REQUESTED_WITH="XMLHttpRequest"
        )

        self.assertEqual(res.status_code, 200)
        self.assertTemplateUsed(res, "builder/resume_list_partial.html")
        self.assertTemplateNotUsed(res, "builder/resume_list.html")
        self.assertContains(res, "Моє резюме")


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


class ResumeApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="apiuser",
            email="api@example.com",
            password="StrongPass123",
        )
        self.other = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="StrongPass123",
        )
        self.resume = Resume.objects.create(
            user=self.user,
            title="API резюме",
            full_name="Іван Петренко",
            profession="Python-розробник",
        )
        self.foreign_resume = Resume.objects.create(
            user=self.other,
            title="Чуже API резюме",
            full_name="Інший Користувач",
            profession="Дизайнер",
        )
        self.list_url = reverse("builder:api_resume_list")

    def detail_url(self, pk):
        return reverse("builder:api_resume_detail", kwargs={"pk": pk})

    def test_api_requires_authentication(self):
        urls = [
            ("get", self.list_url),
            ("post", self.list_url),
            ("get", self.detail_url(self.resume.pk)),
            ("put", self.detail_url(self.resume.pk)),
            ("patch", self.detail_url(self.resume.pk)),
            ("delete", self.detail_url(self.resume.pk)),
        ]

        for method, url in urls:
            with self.subTest(method=method, url=url):
                response = getattr(self.client, method)(url, content_type="application/json")

                self.assertIn(response.status_code, (401, 403))

        self.assertTrue(Resume.objects.filter(pk=self.resume.pk).exists())

    def test_api_list_returns_only_own_resumes(self):
        self.client.force_login(self.user)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        titles = [item["title"] for item in response.json()]
        self.assertEqual(titles, ["API резюме"])

    def test_api_detail_returns_own_resume(self):
        self.client.force_login(self.user)

        response = self.client.get(self.detail_url(self.resume.pk))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "API резюме")

    def test_api_detail_of_foreign_resume_returns_404(self):
        self.client.force_login(self.user)

        response = self.client.get(self.detail_url(self.foreign_resume.pk))

        self.assertEqual(response.status_code, 404)

    def test_api_create_assigns_current_user_and_ignores_sent_user(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.list_url,
            {
                "user": self.other.pk,
                "title": "Нове API резюме",
                "full_name": "Іван Петренко",
                "profession": "Python-розробник",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        created = Resume.objects.get(title="Нове API резюме")
        self.assertEqual(created.user, self.user)
        self.assertEqual(response.json()["user"], self.user.pk)

    def test_api_create_validates_required_fields(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.list_url,
            {"title": "Без ПІБ"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("full_name", response.json())
        self.assertIn("profession", response.json())
        self.assertFalse(Resume.objects.filter(title="Без ПІБ").exists())

    def test_api_update_own_resume(self):
        self.client.force_login(self.user)

        response = self.client.patch(
            self.detail_url(self.resume.pk),
            {"profession": "Senior Python-розробник"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.profession, "Senior Python-розробник")

    def test_api_update_cannot_change_owner(self):
        self.client.force_login(self.user)

        response = self.client.patch(
            self.detail_url(self.resume.pk),
            {"user": self.other.pk},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.user, self.user)

    def test_api_put_updates_own_resume(self):
        self.client.force_login(self.user)

        response = self.client.put(
            self.detail_url(self.resume.pk),
            {
                "title": "Оновлене резюме",
                "full_name": "Іван Петренко",
                "profession": "Python-розробник",
                "phone": "",
                "email": "",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.resume.refresh_from_db()
        self.assertEqual(self.resume.title, "Оновлене резюме")

    def test_api_cannot_modify_or_delete_foreign_resume(self):
        self.client.force_login(self.user)

        patch_response = self.client.patch(
            self.detail_url(self.foreign_resume.pk),
            {"title": "Зламано"},
            content_type="application/json",
        )
        delete_response = self.client.delete(self.detail_url(self.foreign_resume.pk))

        self.assertEqual(patch_response.status_code, 404)
        self.assertEqual(delete_response.status_code, 404)
        self.foreign_resume.refresh_from_db()
        self.assertEqual(self.foreign_resume.title, "Чуже API резюме")

    def test_api_delete_own_resume(self):
        self.client.force_login(self.user)

        response = self.client.delete(self.detail_url(self.resume.pk))

        self.assertEqual(response.status_code, 204)
        self.assertFalse(Resume.objects.filter(pk=self.resume.pk).exists())
        self.assertTrue(Resume.objects.filter(pk=self.foreign_resume.pk).exists())
