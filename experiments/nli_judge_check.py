# experiments/nli_judge_check.py
"""실제 NLI 모델로 판정을 확인한다. 문장은 직접 만든 가상 예시다. 실행: python -m experiments.nli_judge_check"""
from core.nli import entail_prob, judge_evidence

# (근거 문장, 기술, 기대)
PAIRS = [
    ("Django 기반 쇼핑몰 API를 구현했다", "Django", "confirmed"),
    ("스프링 프레임워크로 게시판을 개발했다", "Spring", "confirmed"),
    ("PostgreSQL로 테이블을 설계했다", "PostgreSQL", "confirmed"),
    ("Pandas로 데이터를 전처리했다", "Pandas", "confirmed"),
    ("Git으로 팀원과 협업했다", "Git", "confirmed"),
    ("외부 API를 FastAPI로 연동했다", "FastAPI", "confirmed"),
    ("Django, DRF, PostgreSQL 사용", "Django", "confirmed"),
    ("Docker를 공부 중이다", "Docker", "weak"),
    ("Redis를 배울 예정이다", "Redis", "weak"),
    ("Kubernetes에 관심이 있다", "Kubernetes", "weak"),
    ("Redis는 사용해 보지 않았다", "Redis", "weak"),
    ("MySQL로 스키마를 설계했다", "PostgreSQL", "weak"),
    ("Django, DRF, PostgreSQL 사용", "Redis", "weak"),
]


def main():
    judged, notice = judge_evidence([{"name": name, "evidence": text} for text, name, _ in PAIRS])
    if notice:
        print(notice)
        return
    wrong = 0
    for (text, name, expected), result in zip(PAIRS, judged):
        ok = result["evidence_status"] == expected
        wrong += not ok
        print(f"{entail_prob(text, name):.3f}  {result['evidence_status']:9}  {'' if ok else '기대와 다름 '}{name} <- {text}")
    print(f"{len(PAIRS)}건 중 기대와 다름 {wrong}건")


if __name__ == "__main__":
    main()
