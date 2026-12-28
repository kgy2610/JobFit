# core/test_portfolio.py
from unittest import mock

from django.test import SimpleTestCase

from core.portfolio import analyze


class AnalyzeTests(SimpleTestCase):
    @mock.patch("core.nli.entail_prob", return_value=0.9)
    @mock.patch("core.nli.load")
    @mock.patch("core.portfolio.extract_portfolio_skills")
    def test_verifies_normalizes_and_judges(self, extract, load, entail_prob):
        extract.return_value = [
            {"name": "스프링", "evidence": "스프링 API를 구현했다"},
            {"name": "Redis", "evidence": "지어낸 문장"},
        ]
        skills, notice = analyze("스프링 API를 구현했다")
        self.assertEqual(
            skills,
            [{"name": "Spring", "evidence": "스프링 API를 구현했다", "evidence_status": "confirmed"}],
        )
        self.assertIsNone(notice)
        entail_prob.assert_called_once_with("스프링 API를 구현했다", "Spring")
