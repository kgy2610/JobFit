# core/portfolio.py
"""가린 포트폴리오 글에서 확인 화면에 보일 기술 목록을 만든다."""
from core.evidence import verify_evidence
from core.extract import extract_portfolio_skills
from core.nli import judge_evidence
from core.normalize import normalize_skills


def analyze(text: str) -> tuple[list[dict], str | None]:
    """text는 마스킹과 정제를 마친 글이다. (기술 목록, NLI 안내)를 반환한다."""
    skills = verify_evidence(extract_portfolio_skills(text), text)
    return judge_evidence(normalize_skills(skills))
