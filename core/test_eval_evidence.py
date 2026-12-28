# core/test_eval_evidence.py
import tempfile
from pathlib import Path

from django.test import SimpleTestCase

from experiments.eval_evidence import read_pairs, score


class ScoreTests(SimpleTestCase):
    def test_counts_false_pass_and_false_reject(self):
        labels = [True, True, False, False, False]
        predictions = [True, False, True, True, False]
        self.assertEqual(score(labels, predictions), (2, 1))


class ReadPairsTests(SimpleTestCase):
    def read(self, text, encoding="utf-8-sig"):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "pairs.csv"
            path.write_bytes(text.encode(encoding))
            return read_pairs(path)

    def test_reads_labels(self):
        rows = self.read("skill,evidence,label\nDjango,문장 1,O\nRedis,문장 2,x\n")
        self.assertEqual([r["label"] for r in rows], [True, False])

    def test_reads_excel_korean_encoding(self):
        rows = self.read("skill,evidence,label\nDjango,문장,O\n", encoding="cp949")
        self.assertEqual(rows[0]["evidence"], "문장")

    def test_rejects_empty_label(self):
        with self.assertRaises(ValueError):
            self.read("skill,evidence,label\nDjango,문장,\n")
