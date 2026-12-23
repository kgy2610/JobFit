# core/test_compare.py
from django.test import SimpleTestCase

from core.compare import compare


def required(name):
    return {"name": name, "type": "required", "evidence": f"{name} 필수"}


def preferred(name):
    return {"name": name, "type": "preferred", "evidence": f"{name} 우대"}


def owned(*names):
    return [{"name": name} for name in names]


def one(portfolio, skills):
    return compare(portfolio, [{"label": "X", "skills": skills}])["companies"][0]


def names(skills):
    return [s["name"] for s in skills]


class CompareTests(SimpleTestCase):
    def test_spec_example(self):
        company = one(
            owned("Java", "Spring Boot", "Docker"),
            [required("Java"), required("Spring Boot"), required("MySQL"), preferred("Docker")],
        )
        self.assertEqual(company["rate"], 71)
        self.assertEqual(names(company["matched"]), ["Java", "Spring", "Docker"])
        self.assertEqual(company["missing"], [required("MySQL")])
        self.assertIsNone(company["excluded_reason"])

    def test_half_is_rounded_up(self):
        skills = [required("a"), required("b"), required("c"), preferred("d"), preferred("e")]
        self.assertEqual(one(owned("d"), skills)["rate"], 13)  # 1 / 8 = 12.5

    def test_matches_aliases_and_ignores_case(self):
        company = one(owned("springboot", "redis"), [required("스프링"), required("Redis")])
        self.assertEqual(company["rate"], 100)

    def test_excluded_portfolio_skill_is_not_owned(self):
        portfolio = [{"name": "Java", "included": False}, {"name": "MySQL", "included": True}]
        company = one(portfolio, [required("Java"), required("MySQL")])
        self.assertEqual(company["rate"], 50)

    def test_duplicate_job_skill_counts_once_as_required(self):
        company = one(owned(), [preferred("Spring"), required("Spring Boot"), preferred("Git")])
        self.assertEqual(company["missing"], [
            {**required("Spring Boot"), "name": "Spring"},
            preferred("Git"),
        ])

    def test_company_without_skills_is_excluded(self):
        result = compare(owned("Java"), [{"label": "빈 공고", "skills": []}])
        company = result["companies"][0]
        self.assertIsNone(company["rate"])
        self.assertTrue(company["excluded_reason"])
        self.assertEqual(result["missing_summary"], [])

    def test_missing_summary_over_three_companies(self):
        result = compare(owned("Java"), [
            {"label": "X", "skills": [required("Java"), required("Redis"), required("Docker")]},
            {"label": "Y", "skills": [preferred("도커"), required("Kafka"), preferred("Docker")]},
            {"label": "Z", "skills": [required("kafka"), required("Docker")]},
        ])
        self.assertEqual(result["missing_summary"], [
            {"name": "Docker", "count": 3},
            {"name": "Kafka", "count": 2},
            {"name": "Redis", "count": 1},
        ])
        self.assertEqual([c["label"] for c in result["companies"]], ["X", "Y", "Z"])
