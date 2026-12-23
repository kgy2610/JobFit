# core/views.py
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from core.access import require_access


def index(request):
    return render(request, "core/index.html")


@require_POST
@require_access
def access_check(request):
    return JsonResponse({"ok": True})
