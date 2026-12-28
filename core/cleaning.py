# core/cleaning.py
"""Claude에 보내기 전에 글을 정제하고 길이를 제한한다 (docs/SPEC.md 1절).

근거 검증의 원문은 여기서 나온 글을 써야 한다.
"""
import html
import re

PORTFOLIO_LIMIT = 20_000
JOB_LIMIT = 8_000

_ESCAPE = re.compile(r'\\(u[0-9a-fA-F]{4}|[ntr"/])')
_ESCAPED = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "/": "/"}
_HIDDEN = re.compile(r"<(script|style)\b.*?</\1\s*>|<!--.*?-->", re.IGNORECASE | re.DOTALL)
# 알려진 HTML 태그만 지운다. List<String> 같은 글은 남긴다.
_BLOCK = "br|p|div|li|ul|ol|table|tr|h[1-6]|hr|section|article|header|footer|dl|dt|dd|blockquote|pre"
_INLINE = (
    "a|b|i|u|em|strong|span|font|img|td|th|tbody|thead|sup|sub|center|code|figure|nav|button"
    "|input|form|label|html|head|body|meta|link"
)
_BLOCK_TAG = re.compile(rf"</?(?:{_BLOCK})(?=[\s/>])[^>]*>", re.IGNORECASE)
_INLINE_TAG = re.compile(rf"</?(?:{_INLINE})(?=[\s/>])[^>]*>", re.IGNORECASE)
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def clean_portfolio(text: str) -> tuple[str, str | None]:
    """(정제한 글, 잘렸을 때의 안내)를 반환한다."""
    return _limit(_tidy(text), PORTFOLIO_LIMIT, "포트폴리오")


def clean_job(text: str) -> tuple[str, str | None]:
    """공고는 HTML과 이스케이프 문자를 먼저 걷어낸다."""
    text = _ESCAPE.sub(_decode, text)
    # \ud83d\ude00처럼 둘로 나뉜 문자를 합친다. 짝이 없는 것은 대체 문자가 된다.
    text = text.encode("utf-16", "surrogatepass").decode("utf-16", "replace")
    text = _HIDDEN.sub(" ", text)
    text = _BLOCK_TAG.sub("\n", text)
    text = _INLINE_TAG.sub("", text)
    return _limit(_tidy(html.unescape(text)), JOB_LIMIT, "공고")


def _decode(match: re.Match) -> str:
    code = match.group(1)
    return chr(int(code[1:], 16)) if code.startswith("u") else _ESCAPED[code]


def _tidy(text: str) -> str:
    text = _CONTROL.sub("", text.replace("\r\n", "\n").replace("\r", "\n"))
    lines = (" ".join(line.split()) for line in text.split("\n"))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _limit(text: str, limit: int, label: str) -> tuple[str, str | None]:
    if len(text) <= limit:
        return text, None
    return text[:limit], f"{label} 글이 {limit:,}자를 넘어 뒷부분은 분석하지 않았습니다."
