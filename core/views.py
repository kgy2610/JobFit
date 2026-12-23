# core/views.py
import time  # 추가

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from core import nli  # 추가
from core.access import require_access


def index(request):
    return render(request, "core/index.html")


@require_POST
@require_access
def access_check(request):
    return JsonResponse({"ok": True})


# 추가: 배포 측정용. 입력은 고정한 샘플 문장만 쓴다.
@require_POST
@require_access
def nli_check(request):
    cold = not nli.is_loaded()
    try:
        started = time.perf_counter()
        nli.load()
        loaded = time.perf_counter()
        score = nli.entail_prob("Django 기반 쇼핑몰 API를 구현했다", "Django")
        finished = time.perf_counter()
    except Exception as error:
        return JsonResponse(
            {
                "skipped": True,
                "message": "NLI 모델을 사용할 수 없어 근거 판정을 건너뜁니다.",
                "error": f"{type(error).__name__}: {error}",
            }
        )
    return JsonResponse(
        {
            "score": score,
            "cold": cold,
            "load_seconds": round(loaded - started, 2),
            "infer_ms": round((finished - loaded) * 1000, 1),
            "peak_memory_mb": _peak_memory_mb(),
        }
    )


def _peak_memory_mb():
    try:
        import resource  # Linux 전용
    except ImportError:
        return None
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
