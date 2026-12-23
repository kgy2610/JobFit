# core/access.py
import hmac
from functools import wraps

from django.conf import settings
from django.http import HttpResponseForbidden


def is_valid_password(provided: str) -> bool:
    expected = settings.ACCESS_PASSWORD
    if not expected or not provided:
        return False
    return hmac.compare_digest(provided.encode(), expected.encode())


def require_access(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not is_valid_password(request.POST.get("access_password", "")):
            return HttpResponseForbidden()
        return view(request, *args, **kwargs)

    return wrapper
