# core/job_url.py
"""공고 링크를 확인하고 요청 주소를 새로 만든다 (SSRF 방지). 접속은 하지 않는다."""
import re
from typing import NamedTuple
from urllib.parse import parse_qs, urlsplit

_NUMBER = re.compile(r"[0-9]{1,12}")
_JOBKOREA_PATH = re.compile(r"/Recruit/GI_Read/([0-9]{1,12})/?", re.IGNORECASE)


class JobLink(NamedTuple):
    site: str
    job_id: str
    url: str  # 접속할 때는 이 주소만 쓴다. 입력한 링크는 쓰지 않는다.


class UnsupportedLink(ValueError):
    """읽을 수 없는 링크. 링크는 메시지에 담지 않는다."""

    def __init__(self):
        super().__init__("읽을 수 없는 링크입니다. 공고를 캡처한 이미지를 올려 주세요.")


def _hosts(domain):
    return {domain, f"www.{domain}", f"m.{domain}"}


def parse_job_url(link: str) -> JobLink:
    try:
        parts = urlsplit(link.strip())
        port = parts.port
    except ValueError:
        raise UnsupportedLink from None
    if (
        parts.scheme not in ("http", "https")
        or "@" in parts.netloc
        or "\\" in parts.netloc
        or port not in (None, 80, 443)
    ):
        raise UnsupportedLink
    if parts.hostname in _hosts("jobkorea.co.kr"):
        match = _JOBKOREA_PATH.fullmatch(parts.path)
        if match:
            job_id = match[1]
            return JobLink("jobkorea", job_id, f"https://www.jobkorea.co.kr/Recruit/GI_Read/{job_id}")
    elif parts.hostname in _hosts("saramin.co.kr"):
        ids = parse_qs(parts.query).get("rec_idx", [])
        if len(ids) == 1 and _NUMBER.fullmatch(ids[0]):
            url = f"https://www.saramin.co.kr/zf_user/jobs/relay/view?rec_idx={ids[0]}"
            return JobLink("saramin", ids[0], url)
    raise UnsupportedLink
