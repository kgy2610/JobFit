# core/test_jobkorea.py
"""아래 HTML은 잡코리아 구조를 본떠 지어낸 것이다."""
import json
from unittest import mock

import requests
from django.test import SimpleTestCase

from core.job_url import parse_job_url
from core.jobkorea import JobReadError, fetch_jobkorea, parse_jobkorea

BODY = (
    "<style>p{color:red}</style><p>지어낸 회사 소개</p>"
    "<p><span>[주요 업무]</span></p><p>- <span>Django</span> API 개발<br>- 복지 서비스 운영</p>"
    "<p>[자격 요건]</p><p>Python 가능자</p><p>■ 우대사항</p><div>AWS 경험</div>"
    "<p><span>[복지 및 혜택</span><span>]</span></p><p>간식 제공</p>"
    "<p>[채용 절차]</p><p>서류 전형</p>"
)


def make_page(body):
    """본문을 Next.js가 보내는 모양(T 블록, 두 조각)으로 감싼다."""
    data = f'1:{{"a":"메뉴"}}\n5b:T{len(body.encode()):x},{body}4e:["$","div",null,{{"t":"우대사항 안내"}}]'
    half = len(data) // 2
    scripts = "".join(
        f"<script>self.__next_f.push([1,{json.dumps(part)}])</script>" for part in (data[:half], data[half:])
    )
    return f"<html><head><title>지어낸 &amp; 회사 채용 - 개발자 | 잡코리아</title></head><body>{scripts}</body></html>"


class ParseTests(SimpleTestCase):
    def test_keeps_only_the_three_sections(self):
        self.assertEqual(
            parse_jobkorea(make_page(BODY)),
            (
                "지어낸 & 회사",
                "[주요 업무]\n- Django API 개발\n- 복지 서비스 운영\n[자격 요건]\nPython 가능자\n■ 우대사항\nAWS 경험",
                None,
            ),
        )

    def test_page_without_sections_is_error(self):
        for page in (
            "<html><body>보안정책 서비스 이용 안내</body></html>",
            make_page('<p><img src="job.png"></p>'),
            make_page("<p>자격 요건을 갖춘 분을 기다립니다</p>"),
        ):
            with self.subTest(page=page[:40]):
                with self.assertRaises(JobReadError) as caught:
                    parse_jobkorea(page)
                self.assertIn("캡처한 이미지", str(caught.exception))


class FetchTests(SimpleTestCase):
    job = parse_job_url("https://m.jobkorea.co.kr/Recruit/GI_Read/1?sc=727")

    def respond(self, status=200, content=b""):
        response = mock.MagicMock(status_code=status)
        response.__enter__.return_value = response
        response.iter_content.return_value = [content]
        return mock.patch("core.jobkorea.requests.get", return_value=response)

    def test_requests_only_built_url_with_own_name_and_no_redirect(self):
        with self.respond(content=make_page(BODY).encode()) as get:
            self.assertIn("Django", fetch_jobkorea(self.job)[1])
        get.assert_called_once_with(
            "https://www.jobkorea.co.kr/Recruit/GI_Read/1",
            headers={"User-Agent": "JobFit/0.1"},
            timeout=10,
            allow_redirects=False,
            stream=True,
        )

    def test_bad_status_and_too_large_are_errors(self):
        for kwargs in ({"status": 302}, {"status": 403}, {"content": b"0" * 2_000_001}):
            with self.subTest(kwargs=list(kwargs)):
                with self.respond(**kwargs), self.assertRaises(JobReadError):
                    fetch_jobkorea(self.job)

    def test_connection_error(self):
        with mock.patch("core.jobkorea.requests.get", side_effect=requests.Timeout):
            with self.assertRaises(JobReadError):
                fetch_jobkorea(self.job)
