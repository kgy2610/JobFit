# core/test_cleaning.py
from django.test import SimpleTestCase

from core.cleaning import JOB_LIMIT, PORTFOLIO_LIMIT, clean_job, clean_portfolio


class CleanJobTests(SimpleTestCase):
    def clean(self, text):
        return clean_job(text)[0]

    def test_removes_tags_scripts_and_comments(self):
        html = '<div class="a"><script>var x = 1;</script><!-- c --><STYLE>p{}</STYLE><p><b>Java</b> 필수</p></div>'
        self.assertEqual(self.clean(html), "Java 필수")

    def test_block_tags_separate_lines(self):
        self.assertEqual(self.clean("<ul><li>Java</li><li>Spring</li></ul>a<br/>b"), "Java\n\nSpring\n\na\nb")

    def test_decodes_escape_sequences(self):
        text = r"\u003cli\u003eJava\u003c\/li\u003e\r\nSpring\t\"Boot\" \uc790\uac15 \ud83d\ude00"
        self.assertEqual(self.clean(text), 'Java\n\nSpring "Boot" 자강 😀')

    def test_keeps_angle_brackets_that_are_not_html(self):
        self.assertEqual(self.clean("List<String> 와 a < b"), "List<String> 와 a < b")

    def test_unescapes_entities_after_removing_tags(self):
        self.assertEqual(self.clean("R&amp;D &lt;div&gt; 경험"), "R&D <div> 경험")

    def test_limit(self):
        self.assertEqual(clean_job("가" * JOB_LIMIT), ("가" * JOB_LIMIT, None))
        text, notice = clean_job("가" * (JOB_LIMIT + 1))
        self.assertEqual(len(text), JOB_LIMIT)
        self.assertTrue(notice)

    def test_limit_applies_after_cleaning(self):
        self.assertIsNone(clean_job("<span></span>" * 2000 + "Java")[1])


class CleanPortfolioTests(SimpleTestCase):
    def test_collapses_whitespace_and_removes_control_characters(self):
        text, notice = clean_portfolio("  Django\x00   API \r\n\r\n\r\n\r\n\t설계\x0c  ")
        self.assertEqual(text, "Django API\n\n설계")
        self.assertIsNone(notice)

    def test_keeps_backslashes_and_tags(self):
        source = r"C:\new\table <div>"
        self.assertEqual(clean_portfolio(source)[0], source)

    def test_limit(self):
        self.assertIsNone(clean_portfolio("a" * PORTFOLIO_LIMIT)[1])
        text, notice = clean_portfolio("a" * (PORTFOLIO_LIMIT + 1))
        self.assertEqual(len(text), PORTFOLIO_LIMIT)
        self.assertTrue(notice)
