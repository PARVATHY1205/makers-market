from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token


def health(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/login/", obtain_auth_token, name="api-login"),
    path("api/health/", health, name="api-health"),
    path("api/", include("stalls.urls")),
]