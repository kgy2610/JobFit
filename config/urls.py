# config/urls.py
from django.urls import path

from core import views

urlpatterns = [
    path("", views.index, name="index"),
    path("access/check", views.access_check, name="access_check"),
    path("nli/check", views.nli_check, name="nli_check"),  # 추가
]
