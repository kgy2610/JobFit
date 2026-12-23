# core/test_highlight.py
from django.test import SimpleTestCase

from core.compare import compare
from core.highlight import highlight


def mine(name, evidence="문장", status="confirmed", **extra):
    return {"name": name, "evidence": evidence, "evidence_status": status, **extra}


def job(name, kind="required"):
    return {"name": name, "type": kind, "evidence": f"{name} 요구"}


class HighlightTests(SimpleTestCase):
    def test_returns_portfolio_evidence_with_job_type_and_order(self):
        portfolio = [mine("Java", "Java 문장"), mine("Spring Boot", "스프링 문장")]
        self.assertEqual(highlight(portfolio, [job("Spring"), job("Java", "preferred")]), [
            {"name": "Spring", "type": "required", "evidence": "스프링 문장", "evidence_status": "confirmed"},
            {"name": "Java", "type": "preferred", "evidence": "Java 문장", "evidence_status": "confirmed"},
        ])

    def test_skips_skills_without_usable_evidence(self):
        portfolio = [
            {"name": "Java", "evidence": None, "evidence_status": None},  # 직접 추가
            mine("MySQL", included=False),
            mine("Git"),  # 공고에 없음
        ]
        self.assertEqual(highlight(portfolio, [job("Java"), job("MySQL")]), [])

    def test_prefers_confirmed_evidence(self):
        portfolio = [mine("Spring", "약한 문장", "weak"), mine("springboot", "확인 문장")]
        self.assertEqual(highlight(portfolio, [job("Spring")])[0]["evidence"], "확인 문장")

    def test_keeps_weak_and_unchecked_with_status(self):
        portfolio = [mine("Java", status="weak"), mine("Git", status="unchecked")]
        result = highlight(portfolio, [job("Java"), job("Git")])
        self.assertEqual([s["evidence_status"] for s in result], ["weak", "unchecked"])

    def test_compare_includes_highlights(self):
        result = compare(
            [mine("Java", "Java 문장"), {"name": "Git", "evidence": None}],
            [{"label": "X", "skills": [job("Java"), job("Git"), job("Redis")]}],
        )
        company = result["companies"][0]
        self.assertEqual([s["name"] for s in company["highlights"]], ["Java"])
        self.assertEqual(company["rate"], 67)
