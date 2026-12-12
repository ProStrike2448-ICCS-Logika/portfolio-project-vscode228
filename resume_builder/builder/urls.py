from django.urls import path

from . import views

app_name = "builder"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
]
