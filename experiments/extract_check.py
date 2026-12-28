# experiments/extract_check.py
"""실제 Claude API로 추출을 확인한다. 가상의 문장만 쓴다. 실행: python -m experiments.extract_check"""
from unittest import mock

import anthropic
from dotenv import load_dotenv

from core import extract

PORTFOLIO = """Django 기반 쇼핑몰 API를 구현했습니다.
PostgreSQL로 테이블을 설계했습니다.
AWS EC2에 Django 서버를 배포했습니다.
Docker를 공부 중입니다.
Redis를 배울 예정입니다.
Kubernetes에 관심이 있습니다.
React 경험이 있는 팀원과 협업했습니다."""
EXPECTED = {"Django", "PostgreSQL", "AWS"}
EXCLUDED = {"Docker", "Redis", "Kubernetes", "React"}

JOB = """주요업무: Spring Boot 기반 API 개발
자격요건: Java 개발 경험 2년 이상, MySQL 사용 경험
우대사항: Docker 사용 경험"""


def main():
    load_dotenv()
    client = anthropic.Anthropic()

    def create(**kwargs):
        response = client.messages.create(**kwargs)
        print("stop_reason:", response.stop_reason, "| usage:", response.usage.input_tokens, "in,",
              response.usage.output_tokens, "out")
        return response

    with mock.patch("core.extract.anthropic.Anthropic") as patched:
        patched.return_value.messages.create = create
        skills = extract.extract_portfolio_skills(PORTFOLIO)
        for skill in skills:
            print(" ", skill)
        names = {s["name"] for s in skills}
        print("빠진 기술:", EXPECTED - names or "없음")
        print("잘못 포함:", EXCLUDED & names or "없음")
        print("원문에 없는 근거:", [s["name"] for s in skills if s["evidence"] not in PORTFOLIO] or "없음")

        for skill in extract.extract_job_skills(JOB):
            print(" ", skill)


if __name__ == "__main__":
    main()
