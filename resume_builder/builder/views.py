from django.contrib.auth.decorators import login_required
from django.shortcuts import render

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
