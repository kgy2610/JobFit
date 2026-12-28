# core/test_result.py
import json
from unittest import mock

from django.test import SimpleTestCase, override_settings

from core.jobkorea import JobReadError

LINK = "https://www.jobkorea.co.kr/Recruit/GI_Read/1?sc=1"
SKILL = {"name": "Django", "type": "required", "evidence": "Django 경험"}


@override_settings(ACCESS_PASSWORD="secret")
class JobAnalyzeTests(SimpleTestCase):
    def post(self, link=LINK, password="secret"):
        return self.client.post("/job/analyze", {"access_password": password, "link": link})

    def test_returns_company_and_skills(self):
        with mock.patch("core.views.fetch_jobkorea", return_value=("지어낸회사", "Django 경험", None)) as fetch, \
                mock.patch("core.views.analyze_job", return_value=[SKILL]) as analyze:
            res = self.post()
        self.assertEqual(res.json(), {"label": "지어낸회사", "skills": [SKILL], "notice": None,
                                      "url": "https://www.jobkorea.co.kr/Recruit/GI_Read/1"})
        self.assertEqual(fetch.call_args.args[0].url, "https://www.jobkorea.co.kr/Recruit/GI_Read/1")
        analyze.assert_called_once_with("Django 경험")

    def test_wrong_password_does_not_connect_or_call_model(self):
        with mock.patch("core.views.fetch_jobkorea") as fetch, mock.patch("core.views.analyze_job") as analyze:
            self.assertEqual(self.post(password="no").status_code, 403)
        fetch.assert_not_called()
        analyze.assert_not_called()

    def test_unsupported_link_is_not_fetched(self):
        saramin = "https://www.saramin.co.kr/zf_user/jobs/relay/view?rec_idx=1"
        for link in ("http://127.0.0.1/x", saramin, ""):
            with self.subTest(link=link), mock.patch("core.views.fetch_jobkorea") as fetch:
                res = self.post(link)
                self.assertEqual(res.status_code, 400)
                self.assertIn("캡처한 이미지", res.json()["error"])
                fetch.assert_not_called()

    def test_read_failure_does_not_call_model(self):
        with mock.patch("core.views.fetch_jobkorea", side_effect=JobReadError), \
                mock.patch("core.views.analyze_job") as analyze:
            res = self.post()
        self.assertEqual(res.status_code, 400)
        analyze.assert_not_called()

    def test_extraction_failure_hides_content(self):
        with mock.patch("core.views.fetch_jobkorea", return_value=(None, "t", None)), \
                mock.patch("core.views.analyze_job", side_effect=RuntimeError("secret job")):
            with self.assertLogs("core.views", "ERROR") as logs:
                res = self.post()
        self.assertEqual(res.status_code, 502)
        self.assertNotIn("secret", res.json()["error"] + "".join(logs.output))


@override_settings(ACCESS_PASSWORD="secret")
class CompareViewTests(SimpleTestCase):
    portfolio = [{"name": "Django", "evidence": "Django로 구현", "evidence_status": "weak", "included": True}]
    companies = [{"label": "A", "skills": [SKILL, {**SKILL, "name": "Java"}]}]

    def post(self, portfolio=None, companies=None, password="secret"):
        return self.client.post("/compare", {
            "access_password": password,
            "portfolio_skills": json.dumps(self.portfolio if portfolio is None else portfolio),
            "companies": json.dumps(self.companies if companies is None else companies),
        })

    def test_compares(self):
        body = self.post().json()
        self.assertEqual(body["companies"][0]["rate"], 50)
        self.assertEqual(body["companies"][0]["highlights"][0]["evidence_status"], "weak")
        self.assertEqual(body["missing_summary"], [{"name": "Java", "count": 1}])

    def test_wrong_password(self):
        self.assertEqual(self.post(password="no").status_code, 403)

    def test_rejects_malformed_input(self):
        bad = (
            {"portfolio": {}},
            {"portfolio": [{"name": 1}]},
            {"companies": []},
            {"companies": self.companies * 6},
            {"companies": [{"label": "A", "skills": [{**SKILL, "type": "x"}]}]},
            {"companies": [{"skills": []}]},
        )
        for kwargs in bad:
            with self.subTest(kwargs=kwargs):
                self.assertEqual(self.post(**kwargs).status_code, 400)
        res = self.client.post("/compare", {"access_password": "secret", "companies": "{"})
        self.assertEqual(res.status_code, 400)


class ResultPageTests(SimpleTestCase):
    def test_page_has_compare_form_and_notice(self):
        html = self.client.get("/").content.decode()
        for part in ('id="job-form"', 'id="link-list"', 'id="results"', "실력을 평가하지 않습니다"):
            self.assertIn(part, html)
