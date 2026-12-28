# core/job.py
"""공고 본문에서 비교에 쓸 기술 목록을 만든다. NLI 판정은 포트폴리오에만 한다."""
from core.evidence import verify_evidence
from core.extract import extract_job_skills
from core.normalize import normalize_skills


def analyze_job(text: str) -> list[dict]:
    """text는 정제를 마친 글, 곧 모델에 보내는 글이다."""
    return normalize_skills(verify_evidence(extract_job_skills(text), text))
