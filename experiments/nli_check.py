import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL = "pongjin/roberta_with_kornli"

tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForSequenceClassification.from_pretrained(MODEL).eval()

def entail_prob(evidence: str, skill: str, template: str = "작성자는 {skill}을(를) 사용했다.") -> float:
    hypothesis = template.format(skill=skill)
    inputs = tok(evidence, hypothesis, return_tensors="pt", truncation=True)
    inputs.pop("token_type_ids", None)
    with torch.no_grad():
        logits = model(**inputs).logits[0]
    probs = logits.softmax(-1)
    ent_idx = [i for i, l in model.config.id2label.items() if "entail" in l.lower()][0]
    return probs[ent_idx].item()

if __name__ == "__main__":
    samples = [
        ("Django 기반 쇼핑몰 API를 구현했다", "Django"),
        ("배포 환경을 직접 구성했다", "Docker"),
        ("캐시 처리를 개선했다", "Redis"),
        ("Django, DRF, PostgreSQL 사용", "Django"),

        ("Redis는 사용해 보지 않았다", "Redis"),
        ("Docker를 공부 중이다", "Docker"),

        ("MySQL로 스키마를 설계했다", "PostgreSQL"),
        ("Spring Boot로 REST API를 구현했다", "Spring"),

        ("스프링 프레임워크로 게시판을 개발했다", "Spring"),

        ("Django, DRF, PostgreSQL 사용", "Redis"),
    ]
    for evidence, skill in samples:
        print(f"{entail_prob(evidence, skill):.3f}  {skill} <- {evidence}")

        templates = [
        "작성자는 {skill}을(를) 사용했다.",
        "작성자는 {skill}을(를) 프로젝트에서 직접 사용한 경험이 있다.",
    ]
    extra = [
        ("Docker를 공부 중이다", "Docker"),
        ("Redis를 배울 예정이다", "Redis"),
        ("Kubernetes에 관심이 있다", "Kubernetes"),
    ]
    for t in templates:
        print("--", t)
        for ev, sk in extra:
            print(f"{entail_prob(ev, sk, t):.3f}  {sk} <- {ev}")

    print("== 전체 샘플 x 두 문구 비교 ==")
    all_samples = samples + extra
    for ev, sk in all_samples:
        a = entail_prob(ev, sk, templates[0])
        b = entail_prob(ev, sk, templates[1])
        print(f"{a:.3f}  {b:.3f}  {sk} <- {ev}")

    templates2 = [
        "작성자는 {skill}을(를) 사용해 개발했다.",
        "작성자는 {skill}(으)로 기능을 구현했다.",
        "작성자는 {skill}을(를) 실제 프로젝트에 적용했다.",
    ]
    print("== 중간 강도 문구 비교 ==")
    for ev, sk in samples + extra:
        vals = " ".join(f"{entail_prob(ev, sk, t):.3f}" for t in templates2)
        print(f"{vals}  {sk} <- {ev}")

    t2 = "작성자는 {skill}(으)로 기능을 구현했다."
    more = [
        ("AWS EC2에 Django 서버를 배포했다", "AWS"),
        ("PostgreSQL로 테이블을 설계했다", "PostgreSQL"),
        ("Pandas로 데이터를 전처리했다", "Pandas"),
        ("Git으로 팀원과 협업했다", "Git"),
        ("외부 API를 FastAPI로 연동했다", "FastAPI"),

        ("Docker 자격증을 준비하고 있다", "Docker"),
        ("Redis 도입을 검토했으나 적용하지 않았다", "Redis"),
        ("Kubernetes 강의를 수강했다", "Kubernetes"),
        ("React 경험이 있는 팀원과 협업했다", "React"),

    ]
    print("== 문구 2 추가 검증 ==")
    for ev, sk in more:
        print(f"{entail_prob(ev, sk, t2):.3f}  {sk} <- {ev}")
