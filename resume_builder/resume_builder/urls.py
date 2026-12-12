from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("custom_auth.urls")),
    path("", include("builder.urls")),
]
