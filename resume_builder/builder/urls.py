from django.urls import path

from . import views

app_name = "builder"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("resumes/", views.ResumeListView.as_view(), name="resume_list"),
    path("resumes/new/", views.ResumeCreateView.as_view(), name="resume_create"),
    path("resumes/<int:pk>/", views.ResumeDetailView.as_view(), name="resume_detail"),
    path(
        "resumes/<int:pk>/edit/",
        views.ResumeUpdateView.as_view(),
        name="resume_update",
    ),
    path(
        "resumes/<int:pk>/delete/",
        views.ResumeDeleteView.as_view(),
        name="resume_delete",
    ),
    path(
        "resumes/<int:resume_pk>/experience/new/",
        views.ExperienceCreateView.as_view(),
        name="experience_create",
    ),
    path(
        "experience/<int:pk>/edit/",
        views.ExperienceUpdateView.as_view(),
        name="experience_update",
    ),
    path(
        "experience/<int:pk>/delete/",
        views.ExperienceDeleteView.as_view(),
        name="experience_delete",
    ),
    path(
        "resumes/<int:resume_pk>/education/new/",
        views.EducationCreateView.as_view(),
        name="education_create",
    ),
    path(
        "education/<int:pk>/edit/",
        views.EducationUpdateView.as_view(),
        name="education_update",
    ),
    path(
        "education/<int:pk>/delete/",
        views.EducationDeleteView.as_view(),
        name="education_delete",
    ),
    path(
        "resumes/<int:resume_pk>/skills/new/",
        views.SkillCreateView.as_view(),
        name="skill_create",
    ),
    path(
        "skill/<int:pk>/edit/",
        views.SkillUpdateView.as_view(),
        name="skill_update",
    ),
    path(
        "skill/<int:pk>/delete/",
        views.SkillDeleteView.as_view(),
        name="skill_delete",
    ),
    path("api/resumes/", views.ResumeListAPI.as_view(), name="api_resume_list"),
    path(
        "api/resumes/<int:pk>/",
        views.ResumeDetailAPI.as_view(),
        name="api_resume_detail",
    ),
]
