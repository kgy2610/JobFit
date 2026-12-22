# core/tests.py
from django.conf import settings
from django.test import SimpleTestCase


class SkeletonTests(SimpleTestCase):
    def test_no_session_auth_admin_messages_apps(self):
        banned = {
            "django.contrib.sessions",
            "django.contrib.auth",
            "django.contrib.admin",
            "django.contrib.messages",
        }
        self.assertFalse(banned & set(settings.INSTALLED_APPS))

    def test_no_database(self):
        # DATABASES = {} 이면 Django가 default를 더미 백엔드로 채운다 (실제 DB 연결 없음)
        self.assertEqual(
            {k: v["ENGINE"] for k, v in settings.DATABASES.items()},
            {"default": "django.db.backends.dummy"},
        )

    def test_no_session_auth_messages_middleware(self):
        for name in settings.MIDDLEWARE:
            self.assertNotIn("sessions", name)
            self.assertNotIn("auth", name)
            self.assertNotIn("messages", name)

    def test_index_returns_200(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_debug_defaults_to_false(self):
        # DEBUG env 미설정 시 False (테스트 러너는 DEBUG를 항상 False로 바꾸므로 설정 모듈을 직접 확인)
        import importlib
        import os
        from unittest import mock

        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DEBUG", None)
            with mock.patch("dotenv.load_dotenv", lambda *a, **k: False):
                import config.settings as s
                importlib.reload(s)
                self.assertFalse(s.DEBUG)
