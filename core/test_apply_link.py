# core/test_apply_link.py
from unittest import mock

from django.test import SimpleTestCase, override_settings


@override_settings(ACCESS_PASSWORD="secret")
class ApplyLinkTests(SimpleTestCase):
    def test_returns_posting_url_without_tracking_values(self):
        link = "https://m.jobkorea.co.kr/Recruit/GI_Read/123?sc=727&traceId=abc"
        with mock.patch("core.views.fetch_jobkorea", return_value=("지어낸회사", "Java", None)), \
                mock.patch("core.views.analyze_job", return_value=[]):
            res = self.client.post("/job/analyze", {"access_password": "secret", "link": link})
        self.assertEqual(res.json()["url"], "https://www.jobkorea.co.kr/Recruit/GI_Read/123")
