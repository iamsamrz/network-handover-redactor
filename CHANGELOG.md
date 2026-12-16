# Changelog

## Unreleased

## [v1.2.0](https://github.com/iamsamrz/network-handover-redactor/releases/tag/v1.2.0) (2026-12-16)

- Added a GitHub Actions workflow that publishes releases from version tags using the matching changelog section.
- Added a pull request checklist for local tests, the 95% coverage minimum, and changelog entries for user-facing changes.
- Documented auto-merge, automatic cleanup of merged branches, and how to prepare release notes.

## [v1.1.0](https://github.com/iamsamrz/network-handover-redactor/releases/tag/v1.1.0) (2026-12-16)

- Added the opt-in `--report` flag. It writes `redaction-report.json` with row counts and nonempty cell counts for masked and visible columns in each input.
- The report leaves out raw cell values, generated aliases, filenames, and paths. Unmasked columns, including ownership, stay visible in the redacted CSVs.

## [v1.0.0](https://github.com/iamsamrz/network-handover-redactor/releases/tag/v1.0.0) (2026-12-16)

- Initial MIT-licensed release of the Python CLI. It masks selected CSV columns with consistent aliases across inputs in the same run.
- Included fictional baseline and proposed inventories that demonstrate an ownership change with site IDs, device names, and management IPs masked.
