import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from psytoolkit_mn.visual import paired_svg

from psytoolkit_mn.core import *
from psytoolkit_mn.io import read_csv, numeric_columns, validate_ids


class CoreTests(unittest.TestCase):
    def test_describe(self):
        result = describe([1, 2, 3, None])
        self.assertEqual(result["n"], 3)
        self.assertEqual(result["missing"], 1)
        self.assertEqual(result["mean"], 2)
        self.assertEqual(result["sample_sd"], 1)

    def test_empty_and_constant(self):
        self.assertIsNone(describe([None])["mean"])
        self.assertIsNone(describe([1])["sample_sd"])
        self.assertEqual(describe([1, 1])["sample_sd"], 0)

    def test_reverse(self):
        self.assertEqual(reverse_score(2, 1, 5), 4)
        self.assertEqual(reverse_score(0, 0, 3), 3)
        self.assertIsNone(reverse_score(None, 1, 5))

    def test_score(self):
        result = score_row([2, 4, 5], 1, 5, [1])
        self.assertEqual(result["items_scored"], [2, 2, 5])
        self.assertEqual(result["complete_sum"], 9)
        self.assertEqual(result["mean"], 3)

    def test_missing(self):
        self.assertFalse(score_row([1, None], 1, 5)["eligible"])
        result = score_row([1, None], 1, 5, min_answered=1)
        self.assertEqual(result["observed_sum"], 1)
        self.assertIsNone(result["complete_sum"])

    def test_invalid_scale(self):
        for arguments in [([6], 1, 5), ([1], 5, 1), ([float("nan")], 1, 5)]:
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                score_row(*arguments)
        with self.assertRaises(ValueError):
            score_row([1, 2], 1, 5, [3])
        with self.assertRaises(ValueError):
            score_row([1], 1, 5, min_answered=0)

    def test_alpha(self):
        a = cronbach_alpha([[1, 1], [2, 2], [3, 3], [None, 2]])
        self.assertAlmostEqual(a["alpha"], 1)
        self.assertEqual(a["complete_n"], 3)
        self.assertEqual(a["excluded_n"], 1)
        self.assertIsNone(cronbach_alpha([[1, 3], [2, 2], [3, 1]])["alpha"])

    def test_negative_alpha_not_clamped(self):
        self.assertLess(cronbach_alpha([[1, 3], [2, 1], [3, 2]])["alpha"], 0)

    def test_alpha_unequal_rows(self):
        with self.assertRaises(ValueError):
            cronbach_alpha([[1, 2], [1]])

    def test_pearson(self):
        result = pearson([1, 2, 3, None], [2, 4, 6, 99])
        self.assertAlmostEqual(result["r"], 1)
        self.assertEqual(result["excluded_n"], 1)
        self.assertIsNone(pearson([1, 1], [1, 2])["r"])
        self.assertAlmostEqual(pearson([1, 2, 3], [3, 2, 1])["r"], -1)

    def test_paired(self):
        r = paired_change([10, 10, 10, 10], [11, 12, 13, None])
        self.assertEqual(r["paired_n"], 3)
        self.assertEqual(r["mean_change"], 2)
        self.assertEqual(r["sd_change"], 1)
        self.assertEqual(r["cohen_dz"], 2)
        self.assertIsNone(paired_change([1, 2], [2, 3])["cohen_dz"])

    def test_reliable_change(self):
        r = reliable_change(100, 118, 5, 5)
        self.assertAlmostEqual(r["threshold_95"], 13.859, places=3)
        self.assertTrue(r["exceeds_threshold"])
        self.assertFalse(reliable_change(100, 103, 5, 5)["exceeds_threshold"])
        with self.assertRaises(ValueError):
            reliable_change(100, 103, 0, 5)

    def test_invalid_numeric(self):
        for v in ["NaN", "inf", "bad"]:
            with self.assertRaises(ValueError):
                number(v)


class IOTests(unittest.TestCase):
    def fixture(self, text):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "data.csv"
        path.write_text(text, encoding="utf-8-sig")
        return path

    def test_csv(self):
        fields, rows = read_csv(self.fixture("код,x,y\nS1,1,2\nS2,,4\n"))
        self.assertEqual(numeric_columns(fields, rows, ["x", "y"]), [[1, None], [2, 4]])
        validate_ids(fields, rows, "код")

    def test_csv_rejects_bad_shape(self):
        for text in ["x,x\n1,2\n", "x,y\n1\n", "x,y\n1,2,3\n", "x,y\n"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                read_csv(self.fixture(text))

    def test_duplicate_codes(self):
        fields, rows = read_csv(self.fixture("id,x\nA,1\n A ,2\n"))
        with self.assertRaises(ValueError):
            validate_ids(fields, rows, "id")

    def test_cli(self):
        cmd = [sys.executable, "-m", "psytoolkit_mn", "paired", "examples/synthetic.csv",
               "--columns", "before", "after", "--id", "participant"]
        run = subprocess.run(cmd, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(run.stdout)["paired_n"], 5)
        self.assertAlmostEqual(json.loads(run.stdout)["mean_change"], 3.8)

    def test_chart(self):
        result = paired_svg(paired_change([1, 2], [2, 3]), "mn")
        self.assertIn("Өмнөх", result)
        self.assertIn("1.5", result)
        ET.fromstring(result)
        ET.fromstring(paired_svg(paired_change([-2, -2], [-1, -1])))
        with self.assertRaises(ValueError):
            paired_svg(paired_change([None], [None]))

    def test_chart_cli(self):
        cmd = [sys.executable, "-m", "psytoolkit_mn", "plot-paired", "examples/synthetic.csv",
               "--columns", "before", "after", "--id", "participant", "--language", "mn"]
        run = subprocess.run(cmd, capture_output=True, text=True, check=True)
        ET.fromstring(run.stdout)
        self.assertNotIn("DEMO-01", run.stdout)

    def test_cli_invalid_column(self):
        cmd = [sys.executable, "-m", "psytoolkit_mn", "describe", "examples/synthetic.csv",
               "--columns", "unknown"]
        run = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn("not in CSV headers", run.stderr)


if __name__ == "__main__":
    unittest.main()
