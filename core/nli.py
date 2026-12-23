# core/nli.py
"""NLI 모델로 근거 문장이 기술 사용을 뒷받침하는지 점수를 낸다."""
from functools import lru_cache

MODEL = "pongjin/roberta_with_kornli"
HYPOTHESIS = "작성자는 {skill}(으)로 기능을 구현했다."


@lru_cache(maxsize=1)
def load():
    # torch는 무겁기 때문에 실제로 쓸 때만 가져온다.
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL).eval()
    return tokenizer, model


def is_loaded() -> bool:
    return load.cache_info().currsize > 0


def entail_prob(evidence: str, skill: str) -> float:
    import torch

    tokenizer, model = load()
    inputs = tokenizer(evidence, HYPOTHESIS.format(skill=skill), return_tensors="pt", truncation=True)
    inputs.pop("token_type_ids", None)
    with torch.no_grad():
        logits = model(**inputs).logits[0]
    index = next(i for i, label in model.config.id2label.items() if "entail" in label.lower())
    return logits.softmax(-1)[index].item()
