# core/jobkorea.py
"""잡코리아 공고에서 주요업무·자격요건·우대사항을 읽는다. 저장하지 않는다."""
import html
import json
import re

import requests
from bs4 import BeautifulSoup

from core.cleaning import clean_job
from core.job_url import JobLink

HEADERS = {"User-Agent": "JobFit/0.1"}  # 브라우저로 위장하지 않는다. 막히면 캡처 이미지를 안내한다.
TIMEOUT = 10
MAX_BYTES = 2_000_000

_TITLE = re.compile(r"<title>(.*?)</title>", re.DOTALL)
_CHUNK = re.compile(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)')
_BLOCK = re.compile(r"[0-9a-f]+:T([0-9a-f]+),")  # 긴 글: 번호:T바이트수(16진수),본문


def _heading(words):
    """한 줄이 제목인 경우만 맞춘다. 예: [주요 업무], ■ 우대사항, 접수 방법 : ..."""
    return re.compile(rf"[^\w]*(?:{words})(?:\s*(?:및|/|·|&)\s*\w+)?[^\w:]*(?::.*)?")


_START = _heading(r"주요\s*업무|담당\s*업무|자격\s*(?:요건|조건)|우대\s*(?:사항|조건)")
_END = _heading(
    r"복지|혜택|복리\s*후생|근무\s*조건|근무\s*환경|채용\s*절차|전형\s*(?:절차|방법)"
    r"|접수\s*(?:방법|기간)|지원\s*방법|유의\s*사항|기타\s*사항|회사\s*소개|기업\s*소개"
)


class JobReadError(Exception):
    """읽지 못한 공고. 원인에는 내용이 섞일 수 있어 담지 않는다."""

    def __init__(self):
        super().__init__("공고를 읽지 못했습니다. 공고를 캡처한 이미지를 올려 주세요.")


def fetch_jobkorea(job: JobLink) -> tuple[str | None, str, str | None]:
    """(회사 이름, 본문, 잘림 안내)를 반환한다. 이름을 못 찾으면 None."""
    try:
        with requests.get(
            job.url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=False, stream=True
        ) as response:
            if response.status_code != 200:
                raise JobReadError
            content = b""
            for chunk in response.iter_content(65536):
                content += chunk
                if len(content) > MAX_BYTES:
                    raise JobReadError
    except requests.RequestException:
        raise JobReadError from None
    return parse_jobkorea(content.decode("utf-8", "replace"))


def parse_jobkorea(page: str) -> tuple[str | None, str, str | None]:
    try:
        data = "".join(json.loads(chunk) for chunk in _CHUNK.findall(page)).encode()
    except ValueError:
        raise JobReadError from None
    text = data.decode("utf-8", "replace")
    for match in _BLOCK.finditer(text):
        start = len(text[: match.end()].encode())
        block = data[start : start + int(match[1], 16)].decode("utf-8", "replace")
        sections = _sections(_lines(block))
        if sections:
            return (_company(page), *clean_job(sections))
    raise JobReadError


def _company(page: str) -> str | None:
    """제목 형식: "회사 채용 - 공고명 | 잡코리아"."""
    title = _TITLE.search(page)
    name, separator, _ = html.unescape(title[1] if title else "").partition(" 채용 - ")
    return name.strip() or None if separator else None


def _lines(block: str) -> list[str]:
    soup = BeautifulSoup(block, "html.parser")
    for tag in soup(["script", "style"]):
        tag.extract()
    # 문단에서만 줄을 나눈다. 글자 모양 태그로는 나누지 않는다.
    for tag in soup(["br", "p", "div", "li", "tr", "h1", "h2", "h3", "h4"]):
        tag.append("\n")
    return [line.strip() for line in soup.get_text().split("\n") if line.strip()]


def _sections(lines: list[str]) -> str:
    kept = []
    for line in lines:
        if kept and _END.fullmatch(line):
            break
        if kept or _START.fullmatch(line):
            kept.append(line)
    return "\n".join(kept)
