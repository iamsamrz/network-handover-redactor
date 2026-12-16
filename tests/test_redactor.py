import csv
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from redactor import write_batch


ROOT = Path(__file__).resolve().parents[1]
MASKED_COLUMNS = ("site_id", "device_name", "management_ip")


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class RedactorCLITests(unittest.TestCase):
    def run_redactor(self, baseline, proposed, output, *options):
        return subprocess.run(
            [
                sys.executable, str(ROOT / "redactor.py"), str(baseline), str(proposed),
                "--mask", "site_id", "--mask", "device_name", "--mask", "management_ip",
                "--output-dir", str(output), *options,
            ],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_masks_the_same_values_and_preserves_ownership_change(self):
        baseline = ROOT / "examples/baseline.csv"
        proposed = ROOT / "examples/proposed.csv"
        with tempfile.TemporaryDirectory() as scratch:
            output = Path(scratch) / "redacted"
            result = self.run_redactor(baseline, proposed, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((output / "redaction-report.json").exists())
            before = read_rows(output / baseline.name)
            after = read_rows(output / proposed.name)

        self.assertEqual(len(before), 2)
        self.assertEqual(len(after), 2)
        for original, masked_before, masked_after in zip(read_rows(baseline), before, after):
            for column in MASKED_COLUMNS:
                with self.subTest(site=original["site_id"], column=column):
                    alias = masked_before[column]
                    self.assertRegex(alias, re.compile(r"^masked-[0-9a-f]{24}$"))
                    self.assertEqual(alias, masked_after[column])
                    self.assertNotIn(original[column], alias)

        for column in MASKED_COLUMNS:
            self.assertNotEqual(before[0][column], before[1][column])
        self.assertEqual(before[0]["owner"], "Network Operations")
        self.assertEqual(after[0]["owner"], "Field Engineering")
        self.assertEqual(before[1], after[1])

    def test_report_contains_counts_without_inventory_values(self):
        baseline = ROOT / "examples/baseline.csv"
        proposed = ROOT / "examples/proposed.csv"
        with tempfile.TemporaryDirectory() as scratch:
            output = Path(scratch) / "redacted"
            result = self.run_redactor(baseline, proposed, output, "--report")
            self.assertEqual(result.returncode, 0, result.stderr)
            report = (output / "redaction-report.json").read_text(encoding="utf-8")
            before = read_rows(output / baseline.name)
            after = read_rows(output / proposed.name)

        summary = {
            "rows": 2,
            "masked_columns": {column: 2 for column in MASKED_COLUMNS},
            "visible_columns": {"owner": 2},
        }
        self.assertEqual(json.loads(report), {"inventories": [summary, summary]})
        for source in (baseline, proposed):
            for row in read_rows(source):
                for value in row.values():
                    self.assertNotIn(value, report)
        for column in MASKED_COLUMNS:
            self.assertEqual(before[0][column], after[0][column])
            self.assertNotIn(before[0][column], report)
        self.assertEqual(before[0]["owner"], "Network Operations")
        self.assertEqual(after[0]["owner"], "Field Engineering")

    def test_report_filename_collision_fails_without_exports(self):
        baseline = ROOT / "examples/baseline.csv"
        with tempfile.TemporaryDirectory() as scratch:
            directory = Path(scratch)
            proposed = directory / "REDACTION-REPORT.JSON"
            proposed.write_bytes(baseline.read_bytes())
            output = directory / "redacted"
            result = self.run_redactor(baseline, proposed, output, "--report")
            self.assertEqual(result.returncode, 2)
            self.assertIn("input filenames must differ from redaction-report.json", result.stderr)
            self.assertFalse(output.exists())

    def test_invalid_proposed_csv_fails_without_partial_exports(self):
        cases = {
            "missing column": (
                "site_id,device_name,owner\ndemo-01,lab-edge-a,Field Engineering\n",
                "missing columns: management_ip",
            ),
            "duplicate header": (
                "site_id,device_name,management_ip,site_id\n",
                "expected unique, nonblank column names",
            ),
            "short row": (
                "site_id,device_name,management_ip,owner\ndemo-01,lab-edge-a,192.0.2.10\n",
                "line 2 has 3 fields, expected 4",
            ),
            "malformed quoting": (
                'site_id,device_name,management_ip,owner\n"demo-01,lab-edge-a,192.0.2.10,Field Engineering\n',
                "unexpected end of data",
            ),
        }
        for case, (contents, message) in cases.items():
            with self.subTest(case=case), tempfile.TemporaryDirectory() as scratch:
                directory = Path(scratch)
                proposed = directory / "invalid.csv"
                proposed.write_text(contents, encoding="utf-8")
                output = directory / "redacted"
                result = self.run_redactor(ROOT / "examples/baseline.csv", proposed, output)
                self.assertEqual(result.returncode, 2)
                self.assertIn("redactor:", result.stderr.lower())
                self.assertIn(message, result.stderr.lower())
                self.assertEqual(result.stdout, "")
                self.assertFalse(output.exists())

    def test_empty_sensitive_fields_stay_empty(self):
        with tempfile.TemporaryDirectory() as scratch:
            directory = Path(scratch)
            header = "site_id,device_name,management_ip,owner\n"
            baseline = directory / "baseline.csv"
            proposed = directory / "proposed.csv"
            baseline.write_text(header + "demo-01,,192.0.2.10,Network Operations\n", encoding="utf-8")
            proposed.write_text(header + "demo-01,,192.0.2.10,Field Engineering\n", encoding="utf-8")
            output = directory / "redacted"
            result = self.run_redactor(baseline, proposed, output, "--report")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(read_rows(output / baseline.name)[0]["device_name"], "")
            self.assertEqual(read_rows(output / proposed.name)[0]["device_name"], "")
            report = json.loads((output / "redaction-report.json").read_text(encoding="utf-8"))
            for inventory in report["inventories"]:
                self.assertEqual(inventory["masked_columns"]["device_name"], 0)

    def test_duplicate_input_filenames_fail_without_exports(self):
        baseline = ROOT / "examples/baseline.csv"
        with tempfile.TemporaryDirectory() as scratch:
            directory = Path(scratch)
            other = directory / baseline.name
            other.write_bytes(baseline.read_bytes())
            output = directory / "redacted"
            result = self.run_redactor(baseline, other, output)
            self.assertEqual(result.returncode, 2)
            self.assertIn("input CSVs must have distinct filenames", result.stderr)
            self.assertFalse(output.exists())

    def test_write_failure_removes_partial_batch(self):
        original_writer = csv.writer

        def writer_with_failure(handle):
            if Path(handle.name).name == "proposed.csv":
                raise OSError("simulated write failure")
            return original_writer(handle)

        with tempfile.TemporaryDirectory() as scratch:
            output = Path(scratch) / "redacted"
            inventories = [("baseline.csv", [["site_id"]]), ("proposed.csv", [["site_id"]])]
            with patch("redactor.csv.writer", side_effect=writer_with_failure):
                with self.assertRaisesRegex(OSError, "simulated write failure"):
                    write_batch(output, inventories)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
