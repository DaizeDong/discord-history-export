"""Plan or execute an authorized Discord bot export without exposing credentials."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_core import (ExportError, NUMERIC_ID, authorize_archive, contains, digest, files_under,
                         inspect_archive, json_bytes, organize, private_topology, resolve_companion, layout_path,
                         summarize, validate_channel_sets)
import skill_config

# Official release source binds the token option to this environment variable.
# See reference/credential-transport.md for immutable upstream evidence.
SUPPORTED_ENV_RELEASES = {"2.47"}
# Without --credential-ref the token is the declared secret, recorded in run.json under this reference.
SECRET_REF = "secret:discord_token"


def credential_reference(reference):
    if reference == SECRET_REF:
        return "secret", "discord_token"
    kind, separator, value = reference.partition(":")
    if separator and kind == "env" and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value):
        return kind, value
    if separator and kind == "file" and value and Path(value).is_absolute():
        return kind, value
    raise ExportError("Credential reference must be env:VARIABLE_NAME or file:ABSOLUTE_PATH; never supply the value.")


def credential_value(reference, cfg):
    kind, name = credential_reference(reference)
    try:
        if kind == "secret":
            value = cfg.secret(name)
        else:
            value = os.environ.get(name, "") if kind == "env" else Path(name).read_text(encoding="utf-8")
    except skill_config.ConfigError as error:
        raise ExportError(str(error)) from None
    except (OSError, UnicodeError):
        raise ExportError("Credential file is unavailable. Check the local reference and file permissions.") from None
    value = value.strip()
    if not value or any(character.isspace() for character in value) or "\x00" in value:
        raise ExportError("Credential is empty or malformed. Initialize the local reference, then retry.")
    return value


def parse_args(argv=None):
    # SUPPRESS keeps unpassed flags out of the namespace, so the configuration fills them.
    parser = argparse.ArgumentParser(description=__doc__, argument_default=argparse.SUPPRESS)
    parser.add_argument("action", choices=("plan", "execute"))
    parser.add_argument("--exporter", help="overrides settings /exporter/path")
    parser.add_argument("--credential-ref", help="env:NAME or file:/abs/path; default: the discord_token secret")
    parser.add_argument("--run-id", required=True)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--guild-id")
    scope.add_argument("--channel-id")
    scope.add_argument("--target", help="a named scope from the companion's targets node")
    parser.add_argument("--after")
    parser.add_argument("--before")
    parser.add_argument("--media", action="store_true", help="overrides settings /export/media and the target")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--config-dir", help="the configuration companion; default: discovered")
    return parser.parse_args(argv)


def settle(args, cfg):
    """The run's arguments after the configuration fills what the command line left out."""
    given = vars(args)
    settled = argparse.Namespace(action=args.action, run_id=args.run_id, resume=given.get("resume", False),
                                 config_dir=given.get("config_dir"),
                                 guild_id=given.get("guild_id"), channel_id=given.get("channel_id"),
                                 after=given.get("after"), before=given.get("before"),
                                 credential_ref=given.get("credential_ref", SECRET_REF),
                                 exporter=cfg.get("settings", "/exporter/path"),
                                 parallel=cfg.get("settings", "/exporter/parallel"),
                                 timeout=cfg.get("settings", "/exporter/timeout_seconds"))
    media = cfg.get("settings", "/export/media")
    if "target" in given:
        target = cfg.collection("targets").get(args.target)
        if target is None:
            raise ExportError("No target named %s. Add it with config_cli.py set targets:%s, or pass "
                              "--guild-id or --channel-id." % (args.target, args.target))
        setattr(settled, target["kind"] + "_id", target["id"])
        settled.after = given.get("after", target["after"])
        settled.before = given.get("before", target["before"])
        if "media" not in given and target["media"] is not None:
            media = target["media"]
    settled.media = bool(media)
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", settled.run_id):
        raise ExportError("Run ID must be 1 to 80 lowercase letters, digits or hyphens, starting with a letter or digit.")
    if settled.run_id.split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}:
        raise ExportError("Run ID cannot be a reserved device filename.")
    if not NUMERIC_ID.fullmatch(settled.guild_id or settled.channel_id):
        raise ExportError("Guild or channel ID must be numeric.")
    dates = []
    for value in (settled.after, settled.before):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None
        except ValueError:
            raise ExportError("Date limits must be valid ISO dates or timestamps.") from None
        dates.append(parsed)
    if all(dates):
        try:
            invalid = dates[0] >= dates[1]
        except TypeError:
            raise ExportError("Use matching timezone notation for both date limits.") from None
        if invalid:
            raise ExportError("--after must precede --before.")
    credential_reference(settled.credential_ref)
    return settled


def configuration(args):
    return {"run_id": args.run_id, "exporter": args.exporter,
            "credential_ref": args.credential_ref, "guild_id": args.guild_id,
            "channel_id": args.channel_id, "after": args.after, "before": args.before, "media": args.media}


def export_command(config, raw, fmt, parallel):
    guild = config["guild_id"]
    command = [config["exporter"], "exportguild" if guild else "export",
               "-g" if guild else "-c", guild or config["channel_id"],
               "-f", "HtmlDark" if fmt == "html" else "Json",
               "-o", str(raw / fmt / "%t" / f"%C [%c].{fmt}"), "--parallel", str(parallel)]
    if guild:
        command.extend(["--include-threads", "All"])
    for option in ("after", "before"):
        if config[option]:
            command.extend(["--" + option, config[option]])
    if config["media"]:
        command.append("--media")
    return command


def exporter_call(command, environment, timeout):
    try:
        return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace",
                              env=environment, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        raise ExportError("Exporter could not finish. Check its executable, access, and timeout; resume the same run after fixing it.") from None


def probe(config, cfg, timeout):
    # Do not transmit a pre-existing token to version/help probes.
    kind, name = credential_reference(config["credential_ref"])
    excluded = {"DISCORD_TOKEN"}
    if kind == "env":
        excluded.add(name)
    if kind == "secret":
        excluded.update(source[4:] for source in cfg.skill.x["secrets"][name]["sources"] if source.startswith("env:"))
    normalize = str.casefold if os.name == "nt" else str
    excluded = {normalize(key) for key in excluded}
    environment = {key: value for key, value in os.environ.items() if normalize(key) not in excluded}
    version = exporter_call([config["exporter"], "--version"], environment, timeout)
    selected = "exportguild" if config["guild_id"] else "export"
    help_result = exporter_call([config["exporter"], selected, "--help"], environment, timeout)
    if version.returncode or help_result.returncode:
        raise ExportError("Exporter version/help probe failed. Install a supported DiscordChatExporter CLI release.")
    match = re.search(r"(?<![0-9A-Za-z.])v?(\d+\.\d+(?:\.\d+)?(?:[-+][A-Za-z0-9.-]+)?)(?![0-9A-Za-z.+-])", version.stdout)
    release = match.group(1) if match else None
    explicit_env_support = "DISCORD_TOKEN" in help_result.stdout
    if release not in SUPPORTED_ENV_RELEASES and not explicit_env_support:
        raise ExportError("Exporter credential transport is unproven. Use the documented supported release or help that declares DISCORD_TOKEN.")
    return {"release": release, "credential_transport": "DISCORD_TOKEN",
            "evidence": "official-tagged-source" if release in SUPPORTED_ENV_RELEASES else "export-command-help"}


def file_receipts(run):
    return [{"path": path.relative_to(run).as_posix(), "size_bytes": path.stat().st_size,
             "sha256": digest(path.read_bytes())}
            for path in files_under(run) if path != run / "manifest.json"]


def verify_existing(run, config, resume):
    if not run.exists():
        return None
    try:
        stored = json.loads((run / "run.json").read_text(encoding="utf-8"))
        manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise ExportError("Existing run lacks valid immutable configuration/receipts. Choose a new run ID.") from None
    if stored != config:
        raise ExportError("Run ID is already bound to a different scope, dates, media option, exporter, or credential reference.")
    if (not isinstance(manifest, dict) or manifest.get("schema_version") != 1
            or manifest.get("run_id") != config["run_id"]
            or manifest.get("status") not in ("complete", "partial", "failed")
            or type(manifest.get("attempt")) is not int or manifest["attempt"] < 1
            or not isinstance(manifest.get("files"), list)):
        raise ExportError("Existing run metadata is malformed. Preserve it and choose a new run ID.")
    current = {item["path"]: item for item in file_receipts(run)}
    recorded = {}
    for item in manifest["files"]:
        if not isinstance(item, dict) or not isinstance(item.get("path"), str) or item["path"] in recorded:
            raise ExportError("Existing run file receipts are malformed.")
        recorded[item["path"]] = item
    if any(current.get(path) != item for path, item in recorded.items()):
        raise ExportError("Existing run files changed. Preserve the run and choose a new run ID.")
    extras = set(current) - set(recorded)
    if extras:
        # An interrupted exporter can create new files after the last receipt. They are preserved
        # as incomplete evidence only within its reserved attempt, never used to declare success.
        active = f"attempts/{manifest['attempt']:04d}/"
        allowed = manifest.get("in_progress") is True and manifest["status"] == "partial"
        if not allowed or any(path != active + "channels.txt" and not path.startswith(active + "raw/") for path in extras):
            raise ExportError("Unrelated files appeared in the run. Preserve it and choose a new run ID.")
    if manifest.get("status") == "complete":
        try:
            validate_receipt_artifacts(run, manifest, config)
        except ExportError as error:
            raise ExportError(f"Completed run failed archive validation: {error} "
                              "Preserve this run and choose a new run ID to export again.") from None
        return manifest
    if not resume:
        raise ExportError("This run is incomplete. Use --resume with the same configuration, or choose a new run ID.")
    return manifest


def validate_receipt_artifacts(run, manifest, config):
    entries = manifest.get("artifacts")
    if not isinstance(entries, list) or not all(isinstance(item, dict) for item in entries):
        raise ExportError("Completed run has malformed artifact receipts.")
    try:
        attempt = run / "attempts" / f"{manifest['attempt']:04d}"
        raw, organized = attempt / "raw", attempt / "organized"
        expected = {}
        for entry in inspect_archive(raw):
            entry["path"] = (organized.relative_to(run) / entry["path"]).as_posix()
            entry["source"] = (raw.relative_to(run) / entry["source"]).as_posix()
            expected[entry["path"]] = entry
        recorded = {entry["path"]: entry for entry in entries}
        if len(recorded) != len(entries) or recorded != expected:
            raise ExportError("Completed receipts must cover every archive artifact exactly once and match its source.")
        # Re-inspect physical organized files so a self-consistent receipt cannot omit artifacts.
        physical = {}
        for entry in inspect_archive(organized / "archive"):
            path = (organized.relative_to(run) / entry["path"]).as_posix()
            physical[path] = {key: value for key, value in entry.items() if key not in ("path", "source")}
        metadata = {path: {key: value for key, value in entry.items() if key not in ("path", "source")}
                    for path, entry in expected.items()}
        if physical != metadata:
            raise ExportError("Completed organized archive differs from its source artifacts.")
        validate_formats(entries, config)
        if manifest.get("summary") != summarize(entries):
            raise ExportError("Completed run summary differs from its artifact receipts.")
    except (KeyError, TypeError, ValueError):
        raise ExportError("Completed run has malformed artifact receipts.") from None


def save_manifest(run, manifest):
    private_topology(run / "manifest.json")
    temporary, _ = private_topology(run / "manifest.json.tmp")
    manifest["files"] = file_receipts(run)
    with temporary.open("xb") as stream:
        stream.write(json_bytes(manifest))
    temporary.replace(run / "manifest.json")


def validate_formats(entries, config):
    json_ids = validate_channel_sets(entries, require_both=True)
    if config["channel_id"] and json_ids != {config["channel_id"]}:
        raise ExportError("Exporter produced a different channel than requested.")
    if config["guild_id"] and any(a.get("guild_id") != config["guild_id"]
                                  for a in entries if a["format"] == "json"):
        raise ExportError("Each JSON channel requires a guild identity matching the requested scope.")


def partial_entries(raw, run):
    entries = []
    for fmt in ("html", "json"):
        folder = raw / fmt
        if not folder.exists():
            continue
        try:
            verified = inspect_archive(folder, allow_empty=True)
        except (ExportError, OSError, UnicodeError):
            continue  # Files stay on disk; invalid or unreadable archives are never verified artifacts.
        for entry in verified:
            entry = dict(entry)
            entry["source"] = entry["path"] = (folder.relative_to(run) / entry["source"]).as_posix()
            entries.append(entry)
    return entries


def execute(args, cfg):
    config = configuration(args)
    lay, root = resolve_companion(args.config_dir)
    run, run_root = private_topology(layout_path(lay, "runs", run=args.run_id), directory=True)
    if not contains(root, run):
        raise ExportError("Run directory escapes the private companion.")
    if run_root != root:
        raise ExportError("Output is inside a nested Git repository. Select a path in the companion itself.")
    companion = root.name
    previous = verify_existing(run, config, args.resume)
    attempt_number = previous.get("attempt", 0) + 1 if previous else 1
    attempt = run / "attempts" / f"{attempt_number:04d}"
    organized = attempt / "organized"
    destinations = ((run / "run.json", False), (run / "manifest.json", False),
                    (run / "manifest.json.tmp", False), (attempt, True),
                    (attempt / "channels.txt", False), (attempt / "raw" / "html", True),
                    (attempt / "raw" / "json", True), (attempt / "organized" / "archive", True))
    for destination, directory in destinations:
        private_topology(destination, directory=directory)
    if not previous or previous['status'] != 'complete':
        authorize_archive(organized, 'runs', directory=True)
    if args.action == "plan":
        return {"schema_version": 1, "status": "planned", "configuration": config,
                "companion": companion, "run_directory": str(run),
                "commands": [export_command(config, attempt / "raw", fmt, args.parallel) for fmt in ("html", "json")]}
    if previous and previous["status"] == "complete":
        return previous
    if attempt.exists():
        raise ExportError("Next attempt directory already exists. Preserve the run and choose a new run ID.")
    provenance = probe(config, cfg, args.timeout)
    # External version/help probes must not leave a stale destination proof.
    for destination, directory in ((run, True), *destinations):
        private_topology(destination, directory=directory)
    authorize_archive(organized, 'runs', directory=True)
    secret = credential_value(config["credential_ref"], cfg)
    environment = dict(os.environ)
    environment["DISCORD_TOKEN"] = secret
    run.mkdir(parents=True, exist_ok=True)
    if previous is None:
        with (run / "run.json").open("xb") as stream:
            stream.write(json_bytes(config))
    manifest = {"schema_version": 1, "run_id": args.run_id, "status": "partial", "attempt": attempt_number, "in_progress": True,
                "companion": companion, "exporter": provenance, "artifacts": [], "summary": summarize([]),
                "issues": ["Export attempt has not completed. Resume with the same configuration."]}
    save_manifest(run, manifest)
    raw = attempt / "raw"
    attempt.mkdir(parents=True)
    channels = attempt / "channels.txt"
    try:
        channel_text = ""
        if config["guild_id"]:
            result = exporter_call([config["exporter"], "channels", "-g", config["guild_id"]], environment, args.timeout)
            if result.returncode:
                raise ExportError("Exporter could not list guild channels. Check bot permissions and resume.")
            rows = []
            for line in result.stdout.replace(secret, "[REDACTED]").splitlines():
                channel_id, separator, display = line.partition("|")
                if separator and NUMERIC_ID.fullmatch(channel_id.strip()):
                    rows.append(channel_id.strip() + " | " + display.strip())
            channel_text = "\n".join(rows) + "\n"
        channels.write_text(channel_text, encoding="utf-8")
        for fmt in ("html", "json"):
            private_topology(raw / fmt, directory=True)
            (raw / fmt).mkdir(parents=True)
            result = exporter_call(export_command(config, raw, fmt, args.parallel), environment, args.timeout)
            if result.returncode:
                raise ExportError(f"Exporter failed during {fmt.upper()} export (exit {result.returncode}). Check bot permissions, connectivity, and date scope; then resume.")
        # DCE chooses the raw basenames; check them before reporting completion.
        private_topology(raw, directory=True)
        entries = inspect_archive(raw)
        validate_formats(entries, config)
        organized_manifest = organize(raw, organized, channels, address='runs')
        rebased = []
        for entry in organized_manifest["artifacts"]:
            entry = dict(entry)
            entry["path"] = (organized.relative_to(run) / entry["path"]).as_posix()
            entry["source"] = (raw.relative_to(run) / entry["source"]).as_posix()
            rebased.append(entry)
        manifest.update(status="complete", artifacts=rebased, summary=summarize(rebased), issues=[])
    except (ExportError, OSError, UnicodeError) as error:
        available = partial_entries(raw, run) if raw.exists() else []
        try:
            has_files = raw.exists() and bool(files_under(raw))
        except (ExportError, OSError):
            # An inaccessible tree cannot prove that no output was produced.
            has_files = True
        status = "partial" if has_files else "failed"
        issue = str(error) if isinstance(error, ExportError) else "Archive I/O failed. Check available disk space and file permissions; then resume."
        manifest.update(status=status, artifacts=available, summary=summarize(available), issues=[issue.replace(secret, "[REDACTED]")])
    finally:
        # Captured child output is never printed or persisted, including failure output.
        environment.pop("DISCORD_TOKEN", None)
        secret = None
    manifest["in_progress"] = False
    save_manifest(run, manifest)
    return manifest


def main(argv=None):
    args = parse_args(argv)
    try:
        cfg = skill_config.load_config(__file__, cli=vars(args))
    except skill_config.ConfigProblem as error:
        print(str(error), file=sys.stderr)
        return 1
    try:
        result = execute(settle(args, cfg), cfg)
        print(json.dumps(result if result["status"] == "planned" else {
            key: result[key] for key in ("status", "run_id", "summary", "issues", "companion")}, ensure_ascii=False))
        return 0 if result["status"] in ("complete", "planned") else 1
    except ExportError as error:
        print(str(error), file=sys.stderr)
        return 1
    except (OSError, UnicodeError, ValueError):
        print("Local preflight or archive I/O failed. Check configuration, paths, and permissions.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
