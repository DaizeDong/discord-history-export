# Roadmap

Committed public work, oldest first. An item leaves this file in the release that ships it, or in the commit that drops it with the reason.

- **R1** Incremental export: a new run can export only messages after the newest message of an earlier complete run with the same scope, instead of re-exporting the whole range. Done when: a second run started from a complete run exports only newer messages, links back to its base run in `manifest.json`, and passes the same HTML, JSON and link validation.
- **R2** Live exporter validation: confirm the supported DCE release end to end with a real authorized bot on Windows, Linux and macOS. Done when: one complete run per platform is recorded as a dated report under `docs/evidence/`, and the Limitations line in README.md is narrowed to what those runs did not cover.
