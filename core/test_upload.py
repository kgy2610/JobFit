# core/test_upload.py
from unittest import mock

from django.core.files.uploadedfile import InMemoryUploadedFile, SimpleUploadedFile
from django.test import SimpleTestCase, override_settings


def make_pdf(*lines):
    """글자가 든 최소 PDF를 만든다(영문만)."""
    stream = "BT /F1 12 Tf 72 720 Td 14 TL " + " ".join(f"({line}) Tj T*" for line in lines) + " ET"
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        "/Resources << /Font << /F1 5 0 R >> >> >>",
        f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    body, offsets = b"%PDF-1.4\n", []
    for number, content in enumerate(objects, 1):
        offsets.append(len(body))
        body += f"{number} 0 obj\n{content}\nendobj\n".encode()
    xref = len(body)
    body += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    body += "".join(f"{offset:010d} 00000 n \n" for offset in offsets).encode()
    body += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode()
    return body


@override_settings(ACCESS_PASSWORD="secret")
class UploadTests(SimpleTestCase):
    def post(self, content=None, filename="p.pdf", name="Gildong Hong", password="secret"):
        data = {"access_password": password, "name": name}
        if content is not None:
            data["portfolio"] = SimpleUploadedFile(filename, content, "application/pdf")
        return self.client.post("/portfolio/upload", data)

    def test_sends_only_masked_text_and_returns_skills(self):
        skills = [{"name": "Django", "evidence": "Built API with Django", "evidence_status": "confirmed"}]
        with mock.patch("core.views.analyze", return_value=(skills, "안내")) as analyze:
            res = self.post(make_pdf("Gildong Hong", "gil@example.com 010-1234-5678", "Built API with Django"))
        masked = "[이름]\n[이메일] [전화번호]\nBuilt API with Django"
        analyze.assert_called_once_with(masked)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), {"skills": skills, "text": masked, "notice": "안내"})

    def test_extraction_failure_is_502(self):
        with mock.patch("core.views.analyze", side_effect=RuntimeError("secret text")):
            with self.assertLogs("core.views", "ERROR") as logs:
                res = self.post(make_pdf("x"))
        self.assertIn("RuntimeError", res.json()["error"])
        self.assertNotIn("secret", "".join(logs.output))
        self.assertEqual(res.status_code, 502)
        self.assertNotIn("secret", res.json()["error"])

    def test_wrong_password_does_not_read_file(self):
        with mock.patch("core.views.extract_text") as extract:
            self.assertEqual(self.post(make_pdf("x"), password="no").status_code, 403)
        extract.assert_not_called()

    def test_rejects_request_over_limit(self):
        res = self.post(b"%PDF" + b"0" * 4_500_000)
        self.assertEqual(res.status_code, 413)
        self.assertTrue(res.json()["error"])

    def test_large_file_stays_in_memory(self):
        with mock.patch("core.views.extract_text", return_value="text") as extract, \
                mock.patch("core.views.analyze", return_value=([], None)):
            self.assertEqual(self.post(b"0" * 3_000_000).status_code, 200)
        self.assertIsInstance(extract.call_args.args[0], InMemoryUploadedFile)

    def test_rejects_missing_or_invalid_input(self):
        pdf = make_pdf("x")
        for kwargs in ({}, {"content": pdf, "filename": "p.txt"}, {"content": pdf, "name": " a "}):
            with self.subTest(kwargs=list(kwargs)):
                res = self.post(**kwargs)
                self.assertEqual(res.status_code, 400)
                self.assertTrue(res.json()["error"])

    def test_pdf_without_text_or_broken_is_error(self):
        for content in (make_pdf(), b"not a pdf"):
            res = self.post(content)
            self.assertEqual(res.status_code, 400)
            self.assertIn("텍스트", res.json()["error"])

    def test_page_has_upload_form(self):
        html = self.client.get("/").content.decode()
        self.assertIn('name="portfolio"', html)
        self.assertIn('name="name"', html)
        self.assertIn("완전하지", html)
        for element in ('id="skill-list"', 'id="add-skill-form"', "근거 약함"):
            self.assertIn(element, html)
