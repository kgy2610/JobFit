# core/test_job_url.py
from django.test import SimpleTestCase

from core.job_url import UnsupportedLink, parse_job_url


class ParseJobUrlTests(SimpleTestCase):
    def test_jobkorea_drops_tracking_values(self):
        for link in (
            "https://www.jobkorea.co.kr/Recruit/GI_Read/12345678?Oem_Code=C1&logpath=1",
            "http://jobkorea.co.kr/Recruit/GI_Read/12345678",
            "https://m.jobkorea.co.kr/Recruit/GI_Read/12345678#top",
            "  https://WWW.JOBKOREA.CO.KR:443/recruit/gi_read/12345678/  ",
        ):
            with self.subTest(link=link):
                job = parse_job_url(link)
                self.assertEqual((job.site, job.job_id), ("jobkorea", "12345678"))
                self.assertEqual(job.url, "https://www.jobkorea.co.kr/Recruit/GI_Read/12345678")

    def test_saramin_uses_only_rec_idx(self):
        for link in (
            "https://www.saramin.co.kr/zf_user/jobs/relay/view?isMypage=no&rec_idx=987654&t_ref=search",
            "https://m.saramin.co.kr/job-search/view?rec_idx=987654",
        ):
            with self.subTest(link=link):
                job = parse_job_url(link)
                self.assertEqual((job.site, job.job_id), ("saramin", "987654"))
                self.assertEqual(job.url, "https://www.saramin.co.kr/zf_user/jobs/relay/view?rec_idx=987654")

    def test_rejects_everything_else(self):
        path = "/Recruit/GI_Read/1"
        for link in (
            "",
            "jobkorea.co.kr" + path,
            "ftp://www.jobkorea.co.kr" + path,
            "file:///etc/passwd",
            "http://127.0.0.1" + path,
            "http://169.254.169.254/latest/meta-data",
            "http://[::1]" + path,
            "http://[abc" + path,
            "https://jobkorea.co.kr.evil.com" + path,
            "https://eviljobkorea.co.kr" + path,
            "https://evil.com/www.jobkorea.co.kr" + path,
            "https://evil.com\\@www.jobkorea.co.kr" + path,
            "https://www.jobkorea.co.kr@evil.com" + path,
            "https://user@www.jobkorea.co.kr" + path,
            "https://www.jobkorea.co.kr:8000" + path,
            "https://www.jobkorea.co.kr:abc" + path,
            "https://www.jobkorea.co.kr./Recruit/GI_Read/1",
            "https://www.jobkorea.co.kr/",
            "https://www.jobkorea.co.kr/Recruit/GI_Read/abc",
            "https://www.jobkorea.co.kr/Recruit/GI_Read/1/../../x",
            "https://www.jobkorea.co.kr/Recruit/GI_Read/１２３",
            "https://www.saramin.co.kr/zf_user/jobs/relay/view",
            "https://www.saramin.co.kr/zf_user/jobs/relay/view?rec_idx=1a",
            "https://www.saramin.co.kr/zf_user/jobs/relay/view?rec_idx=1&rec_idx=2",
        ):
            with self.subTest(link=link):
                with self.assertRaises(UnsupportedLink) as caught:
                    parse_job_url(link)
                self.assertIn("캡처한 이미지", str(caught.exception))
