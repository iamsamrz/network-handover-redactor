# Network Handover Redactor

[![Tests](https://github.com/iamsamrz/network-handover-redactor/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/iamsamrz/network-handover-redactor/actions/workflows/tests.yml) [![Latest release](https://img.shields.io/github/v/release/iamsamrz/network-handover-redactor?label=release)](https://github.com/iamsamrz/network-handover-redactor/releases/latest) [![License: MIT](https://img.shields.io/github/license/iamsamrz/network-handover-redactor?label=license)](https://github.com/iamsamrz/network-handover-redactor/blob/main/LICENSE) [![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue)](#quick-start) [![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fiamsamrz%2Fnetwork-handover-redactor%2Frefs%2Fheads%2Fcoverage-badge%2Fcoverage-badge.json&style=flat)](https://github.com/iamsamrz/network-handover-redactor/actions/workflows/tests.yml)

Mask selected columns in CSV inventories before sharing them for handover review.
Matching values in the same column get the same alias across every file in a
single run. Reviewers can compare snapshots and still see changes in fields
such as ownership.

[Try the live Handover Redactor demo](https://www.samzemeer.com/#handover-redactor-demo) with the two fictional inventory snapshots.

## Quick start

Requires Python 3.9 or newer and uses the standard library. Run both fictional
snapshots together from the repository root.

```sh
python3 redactor.py examples/baseline.csv examples/proposed.csv \
  --mask site_id --mask device_name --mask management_ip \
  --output-dir redacted
```

Compare `redacted/baseline.csv` with `redacted/proposed.csv`. The first row has
the same three aliases in both files, and its owner changes from Network
Operations to Field Engineering. The second row matches across both files.

Each invocation creates a fresh random key and keeps it in memory. Include all
files you want to compare in one invocation. Matching is exact and scoped to
the column name. Empty cells stay empty, and columns you leave out of
`--mask` keep their original values. Use an output directory that does not
already exist.

Review exported files before sharing. Unmasked fields can still contain
sensitive information, and repeated aliases reveal which rows share a value.

## Redaction report

Add `--report` to the quick-start command to write `redaction-report.json`
alongside the redacted CSVs. It lists one summary per input, in command-line
order, with the row count and nonempty cell counts for each masked and visible
column. Blank cells count as zero. The report omits input filenames, paths,
raw cell values, and generated aliases.

For each fictional sample, the report shows two rows, two masked cells each
for `site_id`, `device_name`, and `management_ip`, and two visible `owner`
cells. The ownership change remains visible in the redacted CSVs.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for release history and upcoming changes.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for local tests, coverage, and the checks
required to merge a pull request.
