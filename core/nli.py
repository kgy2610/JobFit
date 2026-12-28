# core/nli.py
"""NLI 모델로 근거 문장이 기술 사용을 뒷받침하는지 점수를 낸다."""
from functools import lru_cache

MODEL = "pongjin/roberta_with_kornli"
HYPOTHESIS = "작성자는 {skill}(으)로 기능을 구현했다."
THRESHOLD = 0.5  # 임시값. 라벨 데이터 평가 후 정한다.
NOTICE = "NLI 모델을 사용할 수 없어 근거 판정을 건너뛰었습니다."


@lru_cache(maxsize=1)
def load():
    # torch는 무겁기 때문에 실제로 쓸 때만 가져온다.
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL).eval()
    return tokenizer, model


def judge_evidence(skills: list[dict]) -> tuple[list[dict], str | None]:
    """포트폴리오 기술에 evidence_status를 붙인다. 삭제하지 않는다. (목록, 안내)를 반환한다."""
    if not skills:
        return [], None
    try:
        load()
        statuses = [
            "confirmed" if entail_prob(s["evidence"], s["name"]) >= THRESHOLD else "weak"
            for s in skills
        ]
        notice = None
    except Exception:  # 근거 문장이 섞일 수 있어 로그에 남기지 않는다.
        statuses = ["unchecked"] * len(skills)
        notice = NOTICE
    return [{**s, "evidence_status": status} for s, status in zip(skills, statuses)], notice


def entail_prob(evidence: str, skill: str) -> float:
    import torch

    tokenizer, model = load()
    inputs = tokenizer(evidence, HYPOTHESIS.format(skill=skill), return_tensors="pt", truncation=True)
    inputs.pop("token_type_ids", None)
    with torch.no_grad():
        logits = model(**inputs).logits[0]
    index = next(i for i, label in model.config.id2label.items() if "entail" in label.lower())
    return logits.softmax(-1)[index].item()
