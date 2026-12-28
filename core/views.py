# core/views.py
import io
import json
import logging
from functools import wraps

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST
from PIL import Image

from core.access import require_access
from core.cleaning import clean_job, clean_portfolio
from core.compare import compare
from core.extract import TYPES
from core.job import analyze_job
from core.job_url import UnsupportedLink, parse_job_url
from core.jobkorea import JobReadError, fetch_jobkorea
from core.masking import mask
from core.pdf import PdfError, extract_text
from core.portfolio import analyze
from core.transcribe import transcribe

logger = logging.getLogger(__name__)
MAX_REQUEST_BYTES = 4_500_000  # Vercel 요청 본문 한도
MAX_COMPANIES = 5
MAX_IMAGES = 8  # 공고 하나를 나눈 조각 수
MAX_IMAGE_WIDTH, MAX_IMAGE_HEIGHT = 1200, 1600  # 화면에서 이 크기로 잘라 보낸다.
IMAGE_TYPES = {"JPEG": "image/jpeg", "PNG": "image/png"}


def index(request):
    return render(request, "core/index.html")


@require_POST
@require_access
def access_check(request):
    return JsonResponse({"ok": True})


def hide_errors(view):
    """처리하지 않은 예외를 Django가 기록하면 메시지에 섞인 내용이 로그에 남는다."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        try:
            return view(request, *args, **kwargs)
        except Exception as error:
            logger.error("%s failed: %s", view.__name__, type(error).__name__)
            return _error("처리 중 오류가 났습니다. 잠시 후 다시 시도해 주세요.", 500)

    return wrapper


def limit_size(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if int(request.META.get("CONTENT_LENGTH") or 0) > MAX_REQUEST_BYTES:
            return _error("파일은 4.5MB를 넘을 수 없습니다.", 413)
        return view(request, *args, **kwargs)

    return wrapper


@require_POST
@hide_errors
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
        return _extraction_error("portfolio", error)
    notice = " ".join(n for n in (cut_notice, nli_notice) if n) or None
    return JsonResponse({"skills": skills, "text": text, "notice": notice})


@require_POST
@hide_errors
@limit_size
@require_access
def job_analyze(request):
    try:
        job = parse_job_url(request.POST.get("link", ""))
        if job.site != "jobkorea":  # 사람인 본문은 이미지라 아직 읽지 못한다.
            raise UnsupportedLink
        label, text, notice = fetch_jobkorea(job)
    except (UnsupportedLink, JobReadError) as error:
        return _error(str(error), 400)
    try:
        skills = analyze_job(text)
    except Exception as error:
        return _extraction_error("job", error)
    return JsonResponse({"label": label, "skills": skills, "notice": notice, "url": job.url})


@require_POST
@hide_errors
@limit_size
@require_access
def job_transcribe(request):
    files = request.FILES.getlist("image")
    images = [_read_image(file) for file in files[:MAX_IMAGES]]
    if not images or len(files) > MAX_IMAGES or None in images:
        return _error(f"JPG 또는 PNG 이미지를 올려 주세요. 긴 이미지는 최대 {MAX_IMAGES}조각까지입니다.", 400)
    try:
        text = transcribe(images)
    except Exception as error:
        return _extraction_error("image", error)
    if not text:
        return _error("이미지에서 글자를 찾지 못했습니다.", 400)
    return JsonResponse({"text": text})


@require_POST
@hide_errors
@limit_size
@require_access
def job_analyze_text(request):
    """사용자가 확인한 전사문에서 기술을 추출한다. 근거 검증의 기준도 이 글이다."""
    text, notice = clean_job(request.POST.get("text", ""))
    if not text:
        return _error("공고 글이 비어 있습니다.", 400)
    try:
        skills = analyze_job(text)
    except Exception as error:
        return _extraction_error("job", error)
    return JsonResponse({"skills": skills, "notice": notice})


def _read_image(file):
    """(media_type, 내용). 지원하지 않거나 너무 크면 None."""
    data = file.read()
    try:
        with Image.open(io.BytesIO(data)) as image:
            width, height = image.size
            media_type = IMAGE_TYPES.get(image.format)
            if not media_type or width > MAX_IMAGE_WIDTH or height > MAX_IMAGE_HEIGHT:
                return None
            image.verify()
    except Exception:
        return None
    return media_type, data


@require_POST
@hide_errors
@limit_size
@require_access
def compare_results(request):
    try:
        portfolio = json.loads(request.POST.get("portfolio_skills", ""))
        companies = json.loads(request.POST.get("companies", ""))
    except ValueError:
        return _error("비교할 내용의 형식이 맞지 않습니다.", 400)
    if not (_is_portfolio(portfolio) and _is_companies(companies)):
        return _error("비교할 내용의 형식이 맞지 않습니다.", 400)
    return JsonResponse(compare(portfolio, companies))


def _is_portfolio(skills):
    return isinstance(skills, list) and all(
        isinstance(s, dict)
        and isinstance(s.get("name"), str)
        and isinstance(s.get("evidence"), (str, type(None)))
        and isinstance(s.get("included"), bool)
        for s in skills
    )


def _is_companies(companies):
    return (
        isinstance(companies, list)
        and 0 < len(companies) <= MAX_COMPANIES
        and all(
            isinstance(c, dict)
            and isinstance(c.get("label"), str)
            and isinstance(c.get("skills"), list)
            and all(
                isinstance(s, dict)
                and isinstance(s.get("name"), str)
                and isinstance(s.get("evidence"), str)
                and s.get("type") in TYPES
                for s in c["skills"]
            )
            for c in companies
        )
    )


def _extraction_error(source, error):
    # 메시지에는 원문이 섞일 수 있어 종류와 상태 코드만 남긴다.
    code = f"{type(error).__name__} {getattr(error, 'status_code', '')}".strip()
    logger.error("%s analyze failed: %s", source, code)
    return _error(f"기술 추출에 실패했습니다. 잠시 후 다시 시도해 주세요. ({code})", 502)


def _error(message, status):
    return JsonResponse({"error": message}, status=status)
