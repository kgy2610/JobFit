# core/test_normalize.py
from django.test import SimpleTestCase

from core.normalize import ALIASES, normalize_name, normalize_skills


class NormalizeTests(SimpleTestCase):
    def test_every_alias_becomes_canonical_name(self):
        for canonical, aliases in ALIASES.items():
            for alias in [canonical, *aliases]:
                with self.subTest(alias=alias):
                    self.assertEqual(normalize_name(alias), canonical)

    def test_spec_examples(self):
        cases = {"Spring Boot": "Spring", "AWS EC2": "AWS", "S3": "AWS", "AWS Lightsail": "AWS", "Lightsail": "AWS",
                 "Boot": "Spring", "전자정부프레임웍": "전자정부프레임워크", "eGovFrame": "전자정부프레임워크", "k8s": "Kubernetes"}
        for alias, canonical in cases.items():
            self.assertEqual(normalize_name(alias), canonical)

    def test_ignores_case_and_outer_spaces(self):
        self.assertEqual(normalize_name("  springboot "), "Spring")
        self.assertEqual(normalize_name("JAVA"), "Java")

    def test_keeps_unknown_name(self):
        self.assertEqual(normalize_name("Redis"), "Redis")
        self.assertEqual(normalize_name("AWS Lambda"), "AWS Lambda")

    def test_java_and_javascript_stay_apart(self):
        self.assertNotEqual(normalize_name("Java"), normalize_name("JavaScript"))

    def test_skills_keep_other_fields_and_input_is_unchanged(self):
        skills = [{"name": "스프링", "type": "required", "evidence": "스프링 경험"}]
        self.assertEqual(
            normalize_skills(skills),
            [{"name": "Spring", "type": "required", "evidence": "스프링 경험"}],
        )
        self.assertEqual(skills[0]["name"], "스프링")
