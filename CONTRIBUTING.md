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
