# core/evidence.py
"""모델이 낸 근거 문장이 원문에 있는지 확인한다 (docs/SPEC.md "근거 검증 1단계")."""


def verify_evidence(skills: list[dict], source: str) -> list[dict]:
    """근거가 원문에 없는 기술은 뺀다. 연속 공백과 줄바꿈의 차이만 허용한다."""
    normalized_source = _collapse(source)
    verified = []
    for skill in skills:
        evidence = _collapse(skill["evidence"])
        if evidence and evidence in normalized_source:
            verified.append(skill)
    return verified


def _collapse(text: str) -> str:
    return " ".join(text.split())
