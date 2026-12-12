from django import forms

from .models import Education, Experience, Resume, Skill


class ResumeForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ("title", "full_name", "profession", "phone", "email")


class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        fields = ("company", "position", "description", "period")


class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ("institution", "degree", "field_of_study", "period")


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ("name", "level")
