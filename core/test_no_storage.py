# core/test_no_storage.py
"""요청을 처리한 뒤 업로드 파일, 공고 내용, 결과가 서버에 남지 않는지 확인한다."""
import contextlib
import io
import json
import logging
import os
import sys
import tempfile
import traceback
from unittest import mock

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, override_settings
from PIL import Image

from core.test_jobkorea import make_page
from core.test_upload import make_pdf

SECRET = "ZZSECRET"  # 이 글자가 어디에도 남으면 안 된다.
_writes = None  # 기록 중일 때만 목록


def _audit(event, args):
    if _writes is None:
        return
    if event == "open":
        path, mode, flags = args
        writing = any(c in mode for c in "wax+") if mode else flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT)
        if writing and not str(path).endswith(".pyc") and "__pycache__" not in str(path):
            _writes.append(str(path))
    elif event in ("os.mkdir", "tempfile.mkstemp", "sqlite3.connect"):
        _writes.append(f"{event} {args[0]}")


sys.addaudithook(_audit)  # 훅은 뗄 수 없어 _writes로 켜고 끈다.


@contextlib.contextmanager
def watch():
    """블록 안의 파일 쓰기, 로그(traceback 포함), 표준 출력을 모은다."""
    global _writes
    seen = {"writes": [], "output": ""}
    logs, out = [], io.StringIO()
    handle = logging.Logger.callHandlers

    def record_log(logger, record):
        logs.append(record.getMessage())
        if record.exc_info:
            logs.append("".join(traceback.format_exception(*record.exc_info)))
        handle(logger, record)

    with mock.patch.object(logging.Logger, "callHandlers", record_log), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        _writes = seen["writes"]
        try:
            yield seen
        finally:
            _writes = None
            seen["output"] = out.getvalue() + "\n".join(logs)


def model_reply(**skill):
    block = mock.Mock(type="text", text=json.dumps({"skills": [skill]}))
    return mock.Mock(stop_reason="end_turn", content=[block])


@override_settings(ACCESS_PASSWORD="secret")
class NoStorageTests(SimpleTestCase):
    def setUp(self):
        self.client.raise_request_exception = False  # 500도 실제처럼 처리한다.

    def upload(self):
        pdf = make_pdf("Gildong Hong", f"Built {SECRET} API with Django")
        return self.client.post("/portfolio/upload", {
            "access_password": "secret", "name": "Gildong Hong",
            "portfolio": SimpleUploadedFile(f"{SECRET}.pdf", pdf),
        })

    def job(self):
        link = f"https://www.jobkorea.co.kr/Recruit/GI_Read/1?t={SECRET}"
        return self.client.post("/job/analyze", {"access_password": "secret", "link": link})

    def transcribe(self):
        buffer = io.BytesIO()
        Image.new("RGB", (10, 10)).save(buffer, "JPEG")
        return self.client.post("/job/transcribe", {
            "access_password": "secret", "image": SimpleUploadedFile(f"{SECRET}.jpg", buffer.getvalue()),
        })

    def analyze_text(self):
        return self.client.post("/job/analyze-text", {"access_password": "secret", "text": f"{SECRET} Django 경험"})

    def compare(self):
        skill = {"name": "Django", "evidence": f"{SECRET} Django", "included": True}
        company = {"label": SECRET, "skills": [{"name": "Django", "type": "required", "evidence": SECRET}]}
        return self.client.post("/compare", {
            "access_password": "secret",
            "portfolio_skills": json.dumps([skill]),
            "companies": json.dumps([company]),
        })

    @contextlib.contextmanager
    def outside(self, model):
        """바깥 경계(Claude, 잡코리아, NLI 모델)만 바꾼다."""
        page = make_page(f"<p>[자격 요건]</p><p>{SECRET} Django 경험</p>").encode()
        response = mock.MagicMock(status_code=200)
        response.__enter__.return_value = response
        response.iter_content.return_value = [page]
        # core.extract와 core.transcribe는 같은 anthropic 모듈을 쓴다.
        with mock.patch("core.extract.anthropic.Anthropic") as anthropic, \
                mock.patch("core.jobkorea.requests.get", return_value=response), \
                mock.patch("core.nli.load"), mock.patch("core.nli.entail_prob", return_value=0.9):
            anthropic.return_value.messages.create.side_effect = model
            yield

    def assert_nothing_left(self, request, status):
        with watch() as seen:
            res = request()
        self.assertEqual(res.status_code, status, res.content)
        self.assertEqual(seen["writes"], [])
        self.assertNotIn(SECRET, seen["output"])
        self.assertNotIn(SECRET, res.cookies.output())
        return res

    def test_success(self):
        def model(**kwargs):
            prompt = kwargs["messages"][0]["content"]
            if isinstance(prompt, list):
                block = mock.Mock(type="text", text=SECRET)
                return mock.Mock(stop_reason="end_turn", content=[block])
            if "Built" in prompt:
                return model_reply(name="Django", evidence=f"Built {SECRET} API with Django")
            return model_reply(name="Django", type="required", evidence=f"{SECRET} Django 경험")

        with self.outside(model):
            # 실제로 내용이 처리됐는지도 확인한다.
            self.assertIn(SECRET, self.assert_nothing_left(self.upload, 200).json()["text"])
            self.assertEqual(len(self.assert_nothing_left(self.job, 200).json()["skills"]), 1)
            self.assert_nothing_left(self.compare, 200)
            self.assertEqual(self.assert_nothing_left(self.transcribe, 200).json()["text"], SECRET)
            self.assert_nothing_left(self.analyze_text, 200)

    def test_extraction_error(self):
        with self.outside(RuntimeError(SECRET)):
            self.assert_nothing_left(self.upload, 502)
            self.assert_nothing_left(self.job, 502)
            self.assert_nothing_left(self.transcribe, 502)
            self.assert_nothing_left(self.analyze_text, 502)

    def test_unexpected_error(self):
        for target, request in (
            ("core.views.mask", self.upload),
            ("core.views.fetch_jobkorea", self.job),
            ("core.views.compare", self.compare),
        ):
            with self.subTest(target=target), self.outside(None), \
                    mock.patch(target, side_effect=RuntimeError(SECRET)):
                self.assert_nothing_left(request, 500)

    def test_watch_detects_leaks(self):
        with tempfile.TemporaryDirectory() as folder, watch() as seen:
            with open(os.path.join(folder, "x"), "w") as file:
                file.write(SECRET)
            logging.getLogger("django.request").error("%s", SECRET)
        self.assertTrue(seen["writes"])
        self.assertIn(SECRET, seen["output"])

    def test_no_database_or_session(self):
        self.assertEqual(settings.DATABASES["default"]["ENGINE"], "django.db.backends.dummy")
        self.assertNotIn("django.contrib.sessions", settings.INSTALLED_APPS)
        self.assertEqual(settings.FILE_UPLOAD_HANDLERS, ["django.core.files.uploadhandler.MemoryFileUploadHandler"])
