# core/compare.py
"""포트폴리오와 공고의 기술을 비교한다 (docs/SPEC.md 2절). 모델을 호출하지 않는다."""
from core.highlight import highlight
from core.normalize import name_key, normalize_skills

POINTS = {"required": 2, "preferred": 1}
NO_SKILLS = "공고에서 기술을 찾지 못했습니다."


def compare(portfolio_skills: list[dict], companies: list[dict]) -> dict:
    owned = {name_key(s["name"]) for s in portfolio_skills if s.get("included", True)}
    results = []
    missing_count = {}  # key -> {"name", "count"}
    for company in companies:
        skills = _unique(company["skills"])
        matched = [s for key, s in skills.items() if key in owned]
        missing = [s for key, s in skills.items() if key not in owned]
        results.append({
            "label": company["label"],
            "rate": _rate(matched, skills.values()) if skills else None,
            "matched": matched,
            "missing": missing,
            "highlights": highlight(portfolio_skills, matched),
            "excluded_reason": None if skills else NO_SKILLS,
        })
        for skill in missing:
            entry = missing_count.setdefault(name_key(skill["name"]), {"name": skill["name"], "count": 0})
            entry["count"] += 1
    # 정렬은 안정적이므로 회사 수가 같으면 먼저 나온 순서가 유지된다.
    summary = sorted(missing_count.values(), key=lambda e: -e["count"])
    return {"companies": results, "missing_summary": summary}


def _unique(skills: list[dict]) -> dict[str, dict]:
    """같은 기술은 하나만 남긴다. 필수와 우대에 모두 있으면 필수로 센다."""
    unique = {}
    for skill in normalize_skills(skills):
        key = name_key(skill["name"])
        if key not in unique or POINTS[skill["type"]] > POINTS[unique[key]["type"]]:
            unique[key] = skill
    return unique


def _rate(matched, skills) -> int:
    have = sum(POINTS[s["type"]] for s in matched)
    total = sum(POINTS[s["type"]] for s in skills)
    return (200 * have + total) // (2 * total)  # 정수 반올림, 0.5는 올림
