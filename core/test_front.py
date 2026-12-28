# core/test_front.py
from django.test import SimpleTestCase


class FrontTests(SimpleTestCase):
    def setUp(self):
        self.html = self.client.get("/").content.decode()

    def test_only_password_screen_is_visible_first(self):
        self.assertIn('id="gate"', self.html)
        self.assertIn('<main id="app" hidden>', self.html)

    def test_has_four_steps(self):
        for step in range(1, 5):
            self.assertIn(f'data-step="{step}"', self.html)

    def test_job_links_are_added_one_by_one(self):
        for part in ('id="add-link-form"', 'id="job-link"', 'id="link-list"'):
            self.assertIn(part, self.html)
        self.assertNotIn('id="job-links"', self.html)

    def test_result_card_has_apply_link(self):
        for part in ("지원하러 가기", 'rel: "noopener noreferrer"', 'target: "_blank"'):
            self.assertIn(part, self.html)

    def test_rate_is_colored_by_range(self):
        for part in ('company.rate <= 40 ? "low" : company.rate <= 80 ? "mid" : "high"',
                     ".low { --rate:", ".mid { --rate:", ".high { --rate:"):
            self.assertIn(part, self.html)

    def test_theme_colors_and_inlined_assets(self):
        for part in ("#393e41", "#f6f7eb", "function goTo(", "Spoqa Han Sans Neo"):
            self.assertIn(part, self.html)
        self.assertNotIn("{%", self.html)
