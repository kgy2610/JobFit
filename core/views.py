# core/views.py
import logging
from functools import wraps

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from core.access import require_access
from core.cleaning import clean_portfolio
from core.masking import mask
from core.pdf import PdfError, extract_text
from core.portfolio import analyze

logger = logging.getLogger(__name__)
MAX_REQUEST_BYTES = 4_500_000  # Vercel 요청 본문 한도


def index(request):
    return render(request, "core/index.html")


@require_POST
@require_access
def access_check(request):
    return JsonResponse({"ok": True})


def limit_size(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if int(request.META.get("CONTENT_LENGTH") or 0) > MAX_REQUEST_BYTES:
            return _error("파일은 4.5MB를 넘을 수 없습니다.", 413)
        return view(request, *args, **kwargs)

    return wrapper


@require_POST
@limit_size
@require_access
def portfolio_upload(request):
    file = request.FILES.get("portfolio")
    name = request.POST.get("name", "").strip()
    if file is None or not file.name.lower().endswith(".pdf"):
        return _error("PDF 파일을 올려 주세요.", 400)
    if len(name) < 2:
        return _error("가릴 이름을 두 글자 이상 입력해 주세요.", 400)
    try:
        text = extract_text(file)
    except PdfError:
        return _error("텍스트를 읽을 수 없는 파일입니다. 텍스트 형식 PDF를 올려 주세요.", 400)
    # 먼저 가리고 자른다. 순서가 바뀌면 이메일이 반쯤 남을 수 있다.
    text, cut_notice = clean_portfolio(mask(text, name))
    try:
        skills, nli_notice = analyze(text)
    except Exception as error:
        # 메시지에는 원문이 섞일 수 있어 종류와 상태 코드만 남긴다.
        code = f"{type(error).__name__} {getattr(error, 'status_code', '')}".strip()
        logger.error("portfolio analyze failed: %s", code)
        return _error(f"기술 추출에 실패했습니다. 잠시 후 다시 시도해 주세요. ({code})", 502)
    notice = " ".join(n for n in (cut_notice, nli_notice) if n) or None
    return JsonResponse({"skills": skills, "text": text, "notice": notice})


def _error(message, status):
    return JsonResponse({"error": message}, status=status)
