# core/masking.py
"""Claude API로 보내기 전에 개인정보를 가린다. 완전하지 않다."""
import re

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
_URL_CHARS = r"[^\s<>()\[\]가-힣]"
_LINK = re.compile(
    rf"(?:https?://|www\.){_URL_CHARS}+"
    r"|(?<![A-Za-z0-9@.-])(?:[A-Za-z0-9-]+\.)*"
    r"(?:github\.com|github\.io|gitlab\.com|notion\.so|notion\.site|velog\.io|tistory\.com|linkedin\.com)"
    rf"(?![A-Za-z0-9-]|\.[A-Za-z0-9])(?:/{_URL_CHARS}*)?"
    # 그 밖의 도메인은 경로가 있을 때만 (Node.js, ASP.NET은 남긴다).
    rf"|(?<![A-Za-z0-9@.-])(?:[A-Za-z0-9-]+\.)+(?:com|io|so|net|org|kr|me|dev|app)/{_URL_CHARS}*"
)
_RESIDENT = re.compile(r"(?<!\d)\d{6}\s?-\s?[1-4]\d{6}(?!\d)")
_PHONE = re.compile(
    r"(?<![\d.])"
    r"(?:\+82[\s.-]?(?:\(0\))?[\s.-]?(?:1[016789]|[2-6]\d?)"
    r"|\(?0(?:1[016789]|2|[3-6]\d|70))"
    r"[\s.)-]{0,3}\d{3,4}[\s.-]?\d{4}(?!\d)"
)

_SIDO = (
    r"(?:서울|부산|대구|인천|광주|대전|울산|세종|경기|강원|충청[남북]|충[남북]|전라[남북]|전[남북]"
    r"|경상[남북]|경[남북]|제주)(?:특별자치시|특별자치도|특별시|광역시|도|시)?"
)
_SIGUNGU = r"[가-힣]+[시군구][ \t]+"
_ADDRESS = re.compile(
    # 시·도 또는 시·군·구가 있어야 주소로 본다.
    rf"(?:{_SIDO}[ \t]+(?:{_SIGUNGU}){{0,3}}|(?:{_SIGUNGU}){{1,3}})"
    r"(?:[가-힣]+[읍면][ \t]+)?"
    r"[가-힣0-9.]+(?:로|길|동|리)"
    r"(?:[ \t]*\d+번?길)?"
    r"[ \t]*\d+(?:-\d+)?(?:번지)?"
    r"(?:,?[ \t]*\d+동)?(?:[ \t]*\d+호)?(?:[ \t]*\d+층)?"
    r"(?![\d가-힣%])"  # "자동 3건" 같은 글은 주소가 아니다.
    r"(?:[ \t]*\([^)\n]*\))?"
)


def mask(text: str, name: str) -> str:
    text = _EMAIL.sub("[이메일]", text)
    text = _LINK.sub("[링크]", text)
    text = _RESIDENT.sub("[주민번호]", text)
    text = _PHONE.sub("[전화번호]", text)
    text = _ADDRESS.sub("[주소]", text)
    letters = [re.escape(c) for c in name if not c.isspace()]
    if letters:  # 글자 사이에 공백이 있어도 지운다.
        text = re.sub(r"\s*".join(letters), "[이름]", text, flags=re.IGNORECASE)
    return text
