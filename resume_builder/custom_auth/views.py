from django.conf import settings
from django.contrib.auth import login, views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.views.generic import CreateView, TemplateView

from .forms import CustomUserCreationForm


class LoginView(views.LoginView):
    template_name = "custom_auth/login.html"
    redirect_authenticated_user = True


class LogoutView(views.LogoutView):
    next_page = "custom_auth:login"


class RegisterView(CreateView):
    template_name = "custom_auth/register.html"
    form_class = CustomUserCreationForm

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect(settings.LOGIN_REDIRECT_URL)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect(settings.LOGIN_REDIRECT_URL)


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "custom_auth/profile.html"
