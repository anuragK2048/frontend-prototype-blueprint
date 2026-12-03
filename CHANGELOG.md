# Changelog

All notable changes to this skill are documented here. Versions follow [SemVer](https://semver.org/) and match `metadata.version` in `SKILL.md`.

## [1.1.0] - 2026-12-03

First public release.

- Repository restructured into the `skills/<name>/` layout used by `npx skills` and `gh skill`.
- Examples made project-agnostic (neutral `projects` domain throughout contracts, prototype seam and IDs).
- Added `license`, author/repository metadata and a "When not to use" section.
- CLI examples use variables and `mktemp` instead of hardcoded paths.
- Added LICENSE (MIT), README, smoke tests and CI validation.
