# Changelog

All notable changes to this project are documented here (Keep a Changelog style).

## [1.0.1] - 2026-12-02

### Added
- PHILOSOPHY.md gives the reason and the rejected alternative for each rule; SKILL.md links it from its invariants.
- DATA.md covers creating, pointing to, moving and pruning the private companion.
- ROADMAP.md lists committed work: incremental export and live exporter validation per platform.

### Fixed
- SKILL.md no longer claims that commit hooks enforce companion visibility. The companion stays private because its remote is created PRIVATE before the first real export.

## [1.0.0] - 2026-12-01

Changes since `7a9d32f`; earlier history is in git.

### Removed
- Browser-driven capture of a user token and guild ID. The skill now works only with an authorized bot credential.

### Changed
- Credentials are local `env:NAME` or `file:ABSOLUTE_PATH` references passed to the exporter through its child `DISCORD_TOKEN` environment. Plan and completed replay never read the credential.
- The organizer keeps the exporter's channel ID folders and filenames instead of renaming by category and channel, and writes an index and a checksummed manifest.
- Output goes only to a separate PRIVATE Git companion: runs under `data/runs/<run-id>/`, standalone archives under `data/organized/<archive-id>/`. Destinations are checked by path before any credential read, probe or write; this checkout is refused. Requires the `fleet_guards` package.

### Added
- `export_history.py plan` and `execute` for one guild or one channel, with ISO date limits and optional media download.
- Immutable runs: `run.json` freezes the scope, completed reruns verify existing files, and `--resume` retries into a new attempt while keeping earlier ones.
- Completion requires HTML and JSON with matching channel ID sets, DCE 2.47 HTML structure, valid local links and JSON message counts.

## [0.1.0] - 2026-06-24

### Changed
- docs: unify repo structure (Skill Repo Spec v1)

### Added
- Initial release: guild-wide Discord history export (HTML + JSON), Playwright-driven token/guild-ID capture, Python reorganize into readable category/channel layout, and encoded fixes for known DiscordChatExporter gotchas.
