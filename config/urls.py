# config/urls.py
from django.urls import path

from core import views

urlpatterns = [
    path("", views.index, name="index"),
    path("access/check", views.access_check, name="access_check"),
    path("portfolio/upload", views.portfolio_upload, name="portfolio_upload"),
    path("job/analyze", views.job_analyze, name="job_analyze"),
    path("job/transcribe", views.job_transcribe, name="job_transcribe"),
    path("job/analyze-text", views.job_analyze_text, name="job_analyze_text"),
    path("compare", views.compare_results, name="compare"),
]
