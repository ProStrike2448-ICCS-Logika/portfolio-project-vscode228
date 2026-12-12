from django.conf import settings
from django.db import models
from django.urls import reverse


class Resume(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="resumes",
        null=True,
        blank=True,
        verbose_name="Користувач",
    )
    title = models.CharField("Назва", max_length=100)
    full_name = models.CharField("ПІБ", max_length=100)
    profession = models.CharField("Професія", max_length=100)
    phone = models.CharField("Телефон", max_length=20, blank=True)
    email = models.EmailField("Електронна пошта", blank=True)

    class Meta:
        verbose_name = "Резюме"
        verbose_name_plural = "Резюме"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("builder:resume_detail", kwargs={"pk": self.pk})


class Experience(models.Model):
    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name="experiences",
        null=True,
        blank=True,
        verbose_name="Резюме",
    )
    company = models.CharField("Компанія", max_length=100)
    position = models.CharField("Посада", max_length=100)
    description = models.TextField("Опис", blank=True)
    period = models.TextField("Період", blank=True)

    class Meta:
        verbose_name = "Досвід роботи"
        verbose_name_plural = "Досвід роботи"

    def __str__(self):
        return self.position


class Education(models.Model):
    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name="education",
        null=True,
        blank=True,
        verbose_name="Резюме",
    )
    institution = models.CharField("Навчальний заклад", max_length=100)
    degree = models.CharField("Ступінь", max_length=100)
    field_of_study = models.CharField("Спеціальність", max_length=100)
    period = models.TextField("Період", blank=True)

    class Meta:
        verbose_name = "Освіта"
        verbose_name_plural = "Освіта"

    def __str__(self):
        return self.institution


class Skill(models.Model):
    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name="skills",
        null=True,
        blank=True,
        verbose_name="Резюме",
    )
    name = models.CharField("Назва", max_length=100)
    level = models.CharField("Рівень", max_length=50)

    class Meta:
        verbose_name = "Навичка"
        verbose_name_plural = "Навички"

    def __str__(self):
        return self.name
