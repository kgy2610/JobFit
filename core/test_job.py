# core/test_job.py
from unittest import mock

from django.test import SimpleTestCase

from core.job import analyze_job


class AnalyzeJobTests(SimpleTestCase):
    @mock.patch("core.job.extract_job_skills")
    def test_verifies_and_normalizes(self, extract):
        extract.return_value = [
            {"name": "스프링", "type": "required", "evidence": "스프링 경험"},
            {"name": "Redis", "type": "preferred", "evidence": "지어낸 문장"},
        ]
        self.assertEqual(
            analyze_job("자격요건 스프링 경험"),
            [{"name": "Spring", "type": "required", "evidence": "스프링 경험"}],
        )
