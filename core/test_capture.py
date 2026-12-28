# core/test_capture.py
import io
from unittest import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, override_settings
from PIL import Image

from core.extract import ExtractionError
from core.transcribe import transcribe


def image(size=(100, 100), format="JPEG"):
    buffer = io.BytesIO()
    Image.new("RGB", size, "white").save(buffer, format)
    return buffer.getvalue()


class TranscribeTests(SimpleTestCase):
    def reply(self, stop_reason="end_turn"):
        block = mock.Mock(type="text", text=" 자격요건 Java ")
        return mock.Mock(stop_reason=stop_reason, content=[block])

    def test_sends_images_in_order_and_returns_text(self):
        with mock.patch("core.transcribe.anthropic.Anthropic") as client:
            create = client.return_value.messages.create
            create.return_value = self.reply()
            self.assertEqual(transcribe([("image/jpeg", b"a"), ("image/png", b"b")]), "자격요건 Java")
        content = create.call_args.kwargs["messages"][0]["content"]
        self.assertEqual([c["source"]["media_type"] for c in content[:2]], ["image/jpeg", "image/png"])

    def test_unfinished_reply_is_error(self):
        with mock.patch("core.transcribe.anthropic.Anthropic") as client:
            client.return_value.messages.create.return_value = self.reply("max_tokens")
            with self.assertRaises(ExtractionError):
                transcribe([("image/jpeg", b"a")])


@override_settings(ACCESS_PASSWORD="secret")
class CaptureViewTests(SimpleTestCase):
    def post_images(self, *contents, password="secret"):
        files = [SimpleUploadedFile(f"{i}.jpg", content) for i, content in enumerate(contents)]
        return self.client.post("/job/transcribe", {"access_password": password, "image": files})

    def post_text(self, text, password="secret"):
        return self.client.post("/job/analyze-text", {"access_password": password, "text": text})

    def test_transcribes(self):
        with mock.patch("core.views.transcribe", return_value="Java") as call:
            res = self.post_images(image(), image(format="PNG"))
        self.assertEqual(res.json(), {"text": "Java"})
        self.assertEqual([m for m, _ in call.call_args.args[0]], ["image/jpeg", "image/png"])

    def test_bad_input_does_not_call_model(self):
        cases = {
            "없음": [], "이미지 아님": [b"not an image"], "너무 큼": [image((100, 2100))],
            "형식": [image(format="BMP")], "너무 많음": [image()] * 9,
        }
        for label, contents in cases.items():
            with self.subTest(label), mock.patch("core.views.transcribe") as call:
                res = self.post_images(*contents)
                self.assertEqual(res.status_code, 400)
                self.assertTrue(res.json()["error"])
                call.assert_not_called()

    def test_wrong_password_does_not_call_model(self):
        with mock.patch("core.views.transcribe") as call, mock.patch("core.views.analyze_job") as analyze:
            self.assertEqual(self.post_images(image(), password="no").status_code, 403)
            self.assertEqual(self.post_text("Java", password="no").status_code, 403)
        call.assert_not_called()
        analyze.assert_not_called()

    def test_no_letters_found(self):
        with mock.patch("core.views.transcribe", return_value=""):
            self.assertEqual(self.post_images(image()).status_code, 400)

    def test_analyzes_confirmed_text(self):
        skill = {"name": "Java", "type": "required", "evidence": "Java 경험"}
        with mock.patch("core.views.analyze_job", return_value=[skill]) as analyze:
            res = self.post_text("  Java 경험  ")
        self.assertEqual(res.json(), {"skills": [skill], "notice": None})
        analyze.assert_called_once_with("Java 경험")
        self.assertEqual(self.post_text("   ").status_code, 400)

    def test_page_has_capture_form(self):
        html = self.client.get("/").content.decode()
        for part in ('id="capture-files"', 'id="capture-label"', 'id="capture-text"', "Ctrl+V", "이미지 전사 기준"):
            self.assertIn(part, html)
