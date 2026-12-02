# Private Archive Data

Real exports live only in a separate PRIVATE Git repository, the companion. Its layout and the retention rule for each path are declared in [storage.contract.json](storage.contract.json); the destination checks the helper runs are in the [Private Storage](skills/discord-history-export/SKILL.md#private-storage) section of SKILL.md. This page covers what you do by hand: create the companion, point the helper at it, read what a run leaves behind, move it, and retire old runs.

## Initialize the Companion

1. Create an empty PRIVATE repository on GitHub, then clone it outside this checkout. The private remote exists before the first real export.
2. Add the setup files the contract declares: a short `README.md`, a `.gitignore` that excludes credential files, a `.gitattributes` that marks `data/raw`, `data/organized` and `data/runs` as `-text` so Git never rewrites exported bytes, and `data/.gitkeep`. Commit them.
3. Set `DISCORD_HISTORY_EXPORT_DATA_DIR` to exactly `<companion>/data`. Without it, the helper asks `fleet_guards.runtime.companion_resolver` to find the companion; with it set but empty or pointing somewhere invalid, the helper fails instead of looking elsewhere.
4. Run `export_history.py plan` with synthetic values. It checks the destination without reading a credential or writing anything. `data/` itself is created only by `execute`.

Until this is done, every command stops with "Private DATA is not initialized". There is no fallback location.

## What a Run Leaves Behind

Each run lives in `data/runs/<run-id>/`:

- `run.json`: the frozen scope, date limits, media choice, exporter path and credential reference. A later call with the same run ID and different values is refused.
- `manifest.json`: status, current attempt number, issues, HTML, JSON and media counts, the message count read from the JSON `messages` arrays, and every file with its relative path, size and SHA-256.
- `attempts/<NNNN>/`: one folder per attempt with the saved channel listing (credential removed), raw HTML and JSON, and the organized archive with its `INDEX.md`.

Archives imported with `reorganize.py` go to `data/organized/<archive-id>/`, with their raw inputs under `data/raw/<archive-id>/` only while a rebuild or verification still needs them.

Only `status: complete` with a zero exit means the run is usable. To inspect a run, open `INDEX.md` in its organized archive; links in the HTML are relative and work from disk.

## Committing and Moving

The helper never stages, commits or pushes. Review a finished run and commit it in the companion yourself. Nothing checks the companion's visibility at commit or push time, so it stays private only because its remote was created PRIVATE; never add a public remote to it.

Manifests record paths relative to the run, so the whole companion can move: clone or move it, then update `DISCORD_HISTORY_EXPORT_DATA_DIR`. Moving the exporter executable is different, because its path is frozen in `run.json`. A completed run replayed with a new exporter path is refused; use a new run ID for new exports.

## Retention

Keep a run whole. Completed replay checks every file in the manifest, including earlier attempts, so deleting one old attempt makes the run unverifiable. Retire a run as a unit once no deliverable, recovery or downstream reference needs it, and only while no exporter or organizer is running against it. Never edit `run.json` or an artifact to make a check pass; export again under a new run ID.

Deleting a file from the working tree does not remove it from the companion's Git history.
