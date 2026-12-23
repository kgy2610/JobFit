# core/highlight.py
"""회사별로 이력서에 강조할 기술을 고른다. 포트폴리오에 근거 문장이 있는 기술만 남긴다."""
from core.normalize import name_key


def highlight(portfolio_skills: list[dict], matched: list[dict]) -> list[dict]:
    """matched는 공고 요구 기술 중 보유한 것이다. evidence는 포트폴리오 문장을 쓴다."""
    evidences = {}
    for skill in portfolio_skills:
        # 직접 추가한 기술은 근거가 없어 제외한다.
        if not skill.get("included", True) or not skill.get("evidence"):
            continue
        key = name_key(skill["name"])
        if key not in evidences or skill.get("evidence_status") == "confirmed":
            evidences[key] = skill

    highlights = []
    for job_skill in matched:
        found = evidences.get(name_key(job_skill["name"]))
        if found:
            highlights.append({
                "name": job_skill["name"],
                "type": job_skill["type"],
                "evidence": found["evidence"],
                "evidence_status": found.get("evidence_status"),
            })
    return highlights
