# core/test_nli.py
from unittest import mock

from django.test import SimpleTestCase

from core.nli import judge_evidence


def skill(name="Django"):
    return {"name": name, "evidence": f"{name} 문장"}


@mock.patch("core.nli.entail_prob")
@mock.patch("core.nli.load")
class JudgeEvidenceTests(SimpleTestCase):
    def test_marks_status_by_threshold_and_keeps_all(self, load, entail_prob):
        entail_prob.side_effect = [0.9, 0.5, 0.499]
        skills = [skill("a"), skill("b"), skill("c")]

        judged, notice = judge_evidence(skills)

        self.assertEqual([s["evidence_status"] for s in judged], ["confirmed", "confirmed", "weak"])
        self.assertEqual([s["name"] for s in judged], ["a", "b", "c"])
        self.assertIsNone(notice)
        self.assertNotIn("evidence_status", skills[0])
        entail_prob.assert_any_call("a 문장", "a")

    def test_load_failure_marks_unchecked_with_notice(self, load, entail_prob):
        load.side_effect = OSError("disk full")
        judged, notice = judge_evidence([skill()])
        self.assertEqual(judged[0]["evidence_status"], "unchecked")
        self.assertTrue(notice)
        entail_prob.assert_not_called()

    def test_inference_failure_marks_all_unchecked(self, load, entail_prob):
        entail_prob.side_effect = [0.9, RuntimeError("x")]
        judged, notice = judge_evidence([skill("a"), skill("b")])
        self.assertEqual([s["evidence_status"] for s in judged], ["unchecked", "unchecked"])
        self.assertTrue(notice)

    def test_empty_list_does_not_load_model(self, load, entail_prob):
        self.assertEqual(judge_evidence([]), ([], None))
        load.assert_not_called()
