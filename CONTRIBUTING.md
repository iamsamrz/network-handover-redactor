# Contributing

Run these commands from the repository root. The CLI supports Python 3.9 and
later. Use Python 3.12 to match the coverage job.

## Run the tests

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m unittest discover -s tests -v
```

The tests use the standard library and run the CLI against fictional CSVs.
To check minimum-version compatibility, run the same test command with Python 3.9.

## Check coverage

With the Python 3.12 environment active, install the coverage version used in CI.

```sh
python -m pip install 'coverage==7.15.4'
python -m coverage erase
python -m coverage run -m unittest discover -s tests -v
python -m coverage combine
python -m coverage report -m
python -m coverage json -o coverage.json
python -c 'import json, sys; coverage = json.load(open("coverage.json"))["totals"]["percent_covered"]; sys.exit(0 if coverage >= 95 else "Coverage is below 95%")'
```

The report shows missing lines and branches in `redactor.py`. The last command
checks the unrounded total against the same 95% minimum used in GitHub Actions.

## Merge requirements

Open a pull request against `main` and keep the branch up to date with
`main`. Both jobs in the [CLI tests workflow](.github/workflows/tests.yml) must pass.

- **`test (3.9)`** runs the suite on the minimum supported Python version.
- **`test (3.12)`** runs the suite with branch coverage and fails below 95%.
  The run includes a `coverage` artifact with the JSON report when coverage
  collection succeeds.

Select **Enable auto-merge** while required checks are pending to queue the
pull request for merging once it meets the requirements.

GitHub automatically deletes eligible pull request branches after merging.

## Changelog entries

Add a short bullet under [Unreleased](CHANGELOG.md#unreleased) in the same pull
request as any user-facing change. Describe what users will notice, such as a new
CLI flag, a change to the CSV or JSON output, or a fix to input validation.
Routine test refactors and formatting-only changes can skip the changelog.

## Preparing a release

1. Add a version heading directly below **Unreleased**. Link the version to its
   GitHub release and put the release date in parentheses using YYYY-MM-DD.
   Follow the [v1.1.0 entry](CHANGELOG.md#v110-2026-12-16) as a format example.
2. Move the bullets included in the release into that section. Keep the
   **Unreleased** heading at the top for future changes.
3. Merge the changelog update and tag that commit with the matching version.
   Use the versioned bullets as the GitHub release notes and verify that the
   changelog heading links to the published release.
