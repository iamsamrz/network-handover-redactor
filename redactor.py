"""Mask selected columns consistently across a batch of inventory CSVs."""

import argparse
import csv
import hashlib
import hmac
import json
import secrets
import shutil
import sys
from pathlib import Path


REPORT_NAME = "redaction-report.json"


def redact_inventory(path, columns, key):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        header = next(reader, [])
        if not header or any(not name.strip() for name in header) or len(set(header)) != len(header):
            raise ValueError(f"{path}: expected unique, nonblank column names")
        missing = columns.difference(header)
        if missing:
            raise ValueError(f"{path}: missing columns: {', '.join(sorted(missing))}")
        selected = [
            (index, column.encode("utf-8") + b"\0")
            for index, column in enumerate(header)
            if column in columns
        ]
        rows = [header]
        for row in reader:
            if len(row) != len(header):
                raise ValueError(f"{path}: line {reader.line_num} has {len(row)} fields, expected {len(header)}")
            for index, prefix in selected:
                if row[index]:
                    value = prefix + row[index].encode("utf-8")
                    digest = hmac.new(key, value, hashlib.sha256).hexdigest()
                    row[index] = f"masked-{digest[:24]}"
            rows.append(row)
        return rows


def summarize_inventory(rows, columns):
    header, *data = rows
    masked = {}
    visible = {}
    for index, column in enumerate(header):
        counts = masked if column in columns else visible
        counts[column] = sum(bool(row[index]) for row in data)
    return {"rows": len(data), "masked_columns": masked, "visible_columns": visible}


def write_batch(output_dir, inventories, report=None):
    output_dir.mkdir()
    try:
        for name, rows in inventories:
            with (output_dir / name).open("x", encoding="utf-8", newline="") as output:
                csv.writer(output).writerows(rows)
        if report is not None:
            with (output_dir / REPORT_NAME).open("x", encoding="utf-8") as output:
                json.dump(report, output, indent=2)
                output.write("\n")
    except (OSError, csv.Error):
        shutil.rmtree(output_dir)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventories", type=Path, nargs="+", metavar="CSV")
    parser.add_argument("--mask", action="append", required=True, metavar="COLUMN", help="Column to mask. Repeat for each column.")
    parser.add_argument("--output-dir", type=Path, required=True, help="New directory for the redacted CSVs.")
    parser.add_argument("--report", action="store_true", help=f"Write {REPORT_NAME} in the output directory.")
    args = parser.parse_args()

    try:
        names = [path.name.casefold() for path in args.inventories]
        if len(set(names)) != len(names):
            raise ValueError("input CSVs must have distinct filenames")
        if args.report and REPORT_NAME in names:
            raise ValueError(f"input filenames must differ from {REPORT_NAME} when --report is used")
        key = secrets.token_bytes(32)
        columns = set(args.mask)
        inventories = [(path.name, redact_inventory(path, columns, key)) for path in args.inventories]
        report = None
        if args.report:
            report = {"inventories": [summarize_inventory(rows, columns) for _, rows in inventories]}
        write_batch(args.output_dir, inventories, report)
    except (OSError, ValueError, csv.Error) as error:
        print(f"redactor: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
