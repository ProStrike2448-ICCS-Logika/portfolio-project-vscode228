from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, render
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)
from rest_framework import generics, permissions

from . import serializers
from .forms import EducationForm, ExperienceForm, ResumeForm, SkillForm
from .models import Education, Experience, Resume, Skill


@login_required
def dashboard(request):
    """Панель користувача зі статистикою його резюме."""
    resumes = Resume.objects.filter(user=request.user)
    context = {
        "resumes": resumes,
        "resume_count": resumes.count(),
        "experience_count": Experience.objects.filter(resume__user=request.user).count(),
        "education_count": Education.objects.filter(resume__user=request.user).count(),
        "skill_count": Skill.objects.filter(resume__user=request.user).count(),
        "recent_resumes": resumes.order_by("-id")[:3],
    }
    return render(request, "builder/dashboard.html", context)


class UserResumeQuerysetMixin:
    """Обмежує вибірку резюме лише резюме поточного користувача."""

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)


class ResumeListView(LoginRequiredMixin, ListView):
    model = Resume
    context_object_name = "resumes"
    template_name = "builder/resume_list.html"
    paginate_by = 6

    def get_queryset(self):
        return Resume.objects.filter(user=self.request.user).order_by("-id")

    def get_template_names(self):
        if self.request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return ["builder/resume_list_partial.html"]
        return [self.template_name]


class ResumeCreateView(LoginRequiredMixin, CreateView):
    model = Resume
    form_class = ResumeForm
    template_name = "builder/resume_form.html"

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class ResumeDetailView(LoginRequiredMixin, UserResumeQuerysetMixin, DetailView):
    model = Resume
    context_object_name = "resume"
    template_name = "builder/resume_detail.html"

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .prefetch_related("experiences", "education", "skills")
        )


class ResumeUpdateView(LoginRequiredMixin, UserResumeQuerysetMixin, UpdateView):
    model = Resume
    form_class = ResumeForm
    template_name = "builder/resume_form.html"
    context_object_name = "resume"


class ResumeDeleteView(LoginRequiredMixin, UserResumeQuerysetMixin, DeleteView):
    model = Resume
    template_name = "builder/resume_confirm_delete.html"
    context_object_name = "resume"
    success_url = reverse_lazy("builder:resume_list")


class ResumeRelatedQuerysetMixin:
    """Дає доступ лише до записів резюме, що належать поточному користувачу."""

    def get_queryset(self):
        return super().get_queryset().filter(resume__user=self.request.user)


class ResumeRelatedMixin(LoginRequiredMixin, ResumeRelatedQuerysetMixin):
    def get_resume_url(self):
        return reverse_lazy(
            "builder:resume_detail", kwargs={"pk": self.object.resume_id}
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        context["cancel_url"] = self.get_resume_url()
        return context

    def get_success_url(self):
        return self.get_resume_url()


class ResumeRelatedCreateView(LoginRequiredMixin, CreateView):
    template_name = "builder/entity_form.html"
    title = ""

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            self.resume = get_object_or_404(
                Resume, pk=kwargs["resume_pk"], user=request.user
            )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.resume = self.resume
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        context["cancel_url"] = self.resume.get_absolute_url()
        return context

    def get_success_url(self):
        return self.resume.get_absolute_url()


class ExperienceCreateView(ResumeRelatedCreateView):
    model = Experience
    form_class = ExperienceForm
    title = "Додати досвід роботи"


class ExperienceUpdateView(ResumeRelatedMixin, UpdateView):
    model = Experience
    form_class = ExperienceForm
    template_name = "builder/entity_form.html"
    title = "Редагування досвіду роботи"


class ExperienceDeleteView(ResumeRelatedMixin, DeleteView):
    model = Experience
    template_name = "builder/entity_confirm_delete.html"
    title = "Видалення досвіду роботи"


class EducationCreateView(ResumeRelatedCreateView):
    model = Education
    form_class = EducationForm
    title = "Додати освіту"


class EducationUpdateView(ResumeRelatedMixin, UpdateView):
    model = Education
    form_class = EducationForm
    template_name = "builder/entity_form.html"
    title = "Редагування освіти"


class EducationDeleteView(ResumeRelatedMixin, DeleteView):
    model = Education
    template_name = "builder/entity_confirm_delete.html"
    title = "Видалення освіти"


class SkillCreateView(ResumeRelatedCreateView):
    model = Skill
    form_class = SkillForm
    title = "Додати навичку"


class SkillUpdateView(ResumeRelatedMixin, UpdateView):
    model = Skill
    form_class = SkillForm
    template_name = "builder/entity_form.html"
    title = "Редагування навички"


class SkillDeleteView(ResumeRelatedMixin, DeleteView):
    model = Skill
    template_name = "builder/entity_confirm_delete.html"
    title = "Видалення навички"


class ResumeListAPI(generics.ListCreateAPIView):
    serializer_class = serializers.ResumeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Resume.objects.filter(user=self.request.user).order_by("-id")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ResumeDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = serializers.ResumeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Resume.objects.filter(user=self.request.user)
