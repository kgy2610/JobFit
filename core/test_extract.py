# core/test_extract.py
import json
from types import SimpleNamespace
from unittest import mock

from django.test import SimpleTestCase

from core.extract import ExtractionError, extract_job_skills, extract_portfolio_skills


def response(text, stop_reason="end_turn"):
    blocks = [SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=text)]
    return SimpleNamespace(content=blocks, stop_reason=stop_reason)


@mock.patch("core.extract.anthropic.Anthropic")
class ExtractTests(SimpleTestCase):
    def reply(self, client, skills, stop_reason="end_turn"):
        create = client.return_value.messages.create
        create.return_value = response(json.dumps({"skills": skills}), stop_reason)
        return create

    def test_returns_portfolio_skills(self, client):
        skill = {"name": "Django", "evidence": "Django로 API를 구현했다."}
        create = self.reply(client, [skill])

        self.assertEqual(extract_portfolio_skills("Django로 API를 구현했다."), [skill])

        kwargs = create.call_args.kwargs
        self.assertEqual(kwargs["model"], "claude-haiku-5-5")
        self.assertEqual(kwargs["max_tokens"], 4000)
        self.assertEqual(kwargs["output_config"]["effort"], "low")
        self.assertIn("Django로 API를 구현했다.", kwargs["messages"][0]["content"])

    def test_returns_job_skills_with_type(self, client):
        skill = {"name": "Java", "type": "required", "evidence": "Java 경험 필수"}
        self.reply(client, [skill])
        self.assertEqual(extract_job_skills("Java 경험 필수"), [skill])

    def test_drops_malformed_items(self, client):
        good = {"name": "Java", "type": "preferred", "evidence": "Java 우대"}
        self.reply(client, [
            good,
            {"name": "", "type": "required", "evidence": "x"},
            {"name": "Go", "type": "required", "evidence": "  "},
            {"name": "C", "type": "other", "evidence": "x"},
            {"name": 1, "type": "required", "evidence": "x"},
            "Python",
        ])
        self.assertEqual(extract_job_skills("Java 우대"), [good])

    def test_broken_json_is_error(self, client):
        client.return_value.messages.create.return_value = response('{"skills": [')
        with self.assertRaises(ExtractionError):
            extract_portfolio_skills("x")

    def test_wrong_shape_is_error(self, client):
        client.return_value.messages.create.return_value = response("[]")
        with self.assertRaises(ExtractionError):
            extract_portfolio_skills("x")

    def test_unfinished_response_is_error(self, client):
        for stop_reason in ("max_tokens", "refusal"):
            self.reply(client, [], stop_reason)
            with self.assertRaises(ExtractionError):
                extract_portfolio_skills("x")
