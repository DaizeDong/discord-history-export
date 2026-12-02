"""Schema 0 -> 1: a data-only companion gains the resolver marker, the secrets README and a
.gitignore that keeps secrets/ out of history. No setting existed before, so nothing is mapped;
run.json files keep their recorded values and are not read."""
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
IGNORED = ("secrets/*", "!secrets/README.md")


def migrate(tree, ctx):
    sys.path.insert(0, str(SCRIPTS))
    import config_cli
    import skill_config
    tree = dict(tree)
    lines = (tree.get(".gitignore") or "").splitlines()
    lines += [line for line in IGNORED if line not in lines]
    tree[".gitignore"] = "\n".join(lines).strip("\n") + "\n"
    tree[".companion"] = ctx["skill"] + "\n"
    tree["secrets/README.md"] = config_cli.secrets_readme(skill_config.Skill(SCRIPTS))
    return tree
