# config/urls.py
from django.urls import path

from core import views

urlpatterns = [
    path("", views.index, name="index"),
    path("access/check", views.access_check, name="access_check"),
    path("portfolio/upload", views.portfolio_upload, name="portfolio_upload"),
]
