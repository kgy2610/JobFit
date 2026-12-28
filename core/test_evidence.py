# core/test_evidence.py
from django.test import SimpleTestCase

from core.evidence import verify_evidence

SOURCE = "Django 기반 쇼핑몰 API를 구현했습니다.\nPostgreSQL로   테이블을\n설계했습니다."


def skill(evidence, **extra):
    return {"name": "x", "evidence": evidence, **extra}


class VerifyEvidenceTests(SimpleTestCase):
    def test_keeps_evidence_found_in_source(self):
        skills = [skill("Django 기반 쇼핑몰 API를 구현했습니다.")]
        self.assertEqual(verify_evidence(skills, SOURCE), skills)

    def test_removes_invented_or_reworded_evidence(self):
        skills = [skill("Redis로 캐시를 구현했습니다."), skill("Django 쇼핑몰 API를 구현했습니다.")]
        self.assertEqual(verify_evidence(skills, SOURCE), [])

    def test_ignores_whitespace_differences(self):
        skills = [skill("PostgreSQL로 테이블을 설계했습니다."), skill("  Django  기반\n쇼핑몰 ")]
        self.assertEqual(verify_evidence(skills, SOURCE), skills)

    def test_case_and_punctuation_must_match(self):
        skills = [skill("django 기반 쇼핑몰"), skill("API를 구현했습니다!")]
        self.assertEqual(verify_evidence(skills, SOURCE), [])

    def test_removes_blank_evidence(self):
        self.assertEqual(verify_evidence([skill(""), skill(" \n ")], SOURCE), [])

    def test_keeps_order_and_type(self):
        skills = [
            skill("PostgreSQL로 테이블을 설계했습니다.", type="preferred"),
            skill("없는 문장", type="required"),
            skill("Django 기반", type="required"),
        ]
        self.assertEqual(verify_evidence(skills, SOURCE), [skills[0], skills[2]])
