"""Reorganize immutable DCE source files inside a private Git companion.

Usage: python reorganize.py --import ID [--config-dir COMPANION]
       python reorganize.py RAW_DIR ORGANIZED_DIR CHANNELS_TXT

--import ID organizes the companion's import ID (its export/ folder and channels.txt) into
archives/ID. The positional form takes the three paths explicitly; ORGANIZED_DIR must still be an
archive folder of the companion's layout.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_core import ExportError, layout_path, organize, resolve_companion


def main(src_root, dst_root, channels_txt):
    return organize(Path(src_root), Path(dst_root), Path(channels_txt))


def from_import(name, companion=None):
    lay, _ = resolve_companion(companion)
    export = layout_path(lay, "import-export", **{"import": name})
    channels = layout_path(lay, "import-channels", **{"import": name})
    if not export.is_dir() or not channels.is_file():
        raise ExportError("Import %s needs export/ and channels.txt in the companion's imports node." % name)
    return organize(export, layout_path(lay, "archives", archive=name), channels)


if __name__ == "__main__":
    argv = sys.argv[1:]
    try:
        if argv[:1] == ["--import"] and len(argv) in (2, 4) and (len(argv) == 2 or argv[2] == "--config-dir"):
            result = from_import(argv[1], argv[3] if len(argv) == 4 else None)
        elif len(argv) == 3 and not argv[0].startswith("-"):
            result = main(*argv)
        else:
            print(__doc__, file=sys.stderr)
            sys.exit(2)
        print(f"Complete: {result['summary']['artifact_count']} verified artifacts; private companion {result['companion']}.")
    except ExportError as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
    except (OSError, UnicodeError):
        print("Archive I/O failed. Check source access and destination permissions.", file=sys.stderr)
        sys.exit(1)
