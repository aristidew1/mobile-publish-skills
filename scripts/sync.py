#!/usr/bin/env python3
"""Mirror the upstream skill packs listed in sources.json into skills/.

Skills are instructions an agent will follow, so a sync refuses anything that is
not plain readable Markdown under an MIT licence. A refusal changes nothing.

  python scripts/sync.py            update to the latest upstream commits
  python scripts/sync.py --check    validate what is in the repository
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "sources.lock.json"
OWN_SKILLS = {"ship-mobile-app"}
# Invisible or direction-changing characters can hide instructions from a reader.
HIDDEN = re.compile("[\u200b\u200c\u200e\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\U000e0000-\U000e007f]")


class Refused(Exception):
    pass


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def check_file(path, label):
    if path.is_symlink():
        raise Refused(f"{label}: symbolic link")
    if path.suffix != ".md":
        raise Refused(f"{label}: only Markdown is accepted, review this file by hand")
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise Refused(f"{label}: not UTF-8 text")
    if HIDDEN.search(text):
        raise Refused(f"{label}: contains hidden characters")


def check_skills(skills):
    folders = sorted(p for p in skills.iterdir() if p.is_dir())
    for folder in folders:
        skill = folder / "SKILL.md"
        if not skill.is_file():
            raise Refused(f"{folder.name}: no SKILL.md")
        head = skill.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n---", 1)[0]
        for field in ("name", "description"):
            if not re.search(rf"^{field}:\s*\S", head, re.M):
                raise Refused(f"{folder.name}: no {field} in SKILL.md")
        for path in folder.rglob("*"):
            if path.is_symlink() or path.is_file():
                check_file(path, path.relative_to(skills).as_posix())
    return [f.name for f in folders]


def copy(src, dst):
    if src.is_symlink() or not src.exists():
        raise Refused(f"{src.name}: missing upstream or a symbolic link")
    if src.is_file():
        if dst.exists():
            raise Refused(f"{dst.name}: provided twice")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return
    for item in sorted(src.rglob("*")):
        if item.is_symlink():
            raise Refused(f"{item.name}: symbolic link")
        if item.is_file():
            target = dst / item.relative_to(src)
            if target.exists():
                raise Refused(f"{target.name}: two projects provide {item.relative_to(src).as_posix()}")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)


def sync():
    sources = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    old = json.loads(LOCK.read_text(encoding="utf-8")) if LOCK.exists() else {}
    new, changes = {}, []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        stage = Path(tmp) / "stage"
        for name in OWN_SKILLS:
            shutil.copytree(ROOT / "skills" / name, stage / "skills" / name)
        for source in sources:
            name, repo = source["name"], source["repo"]
            clone = Path(tmp) / "clones" / name
            git("-c", "core.autocrlf=false", "clone", "-q", "--depth", "1", f"https://github.com/{repo}", str(clone))
            commit = git("rev-parse", "HEAD", cwd=clone)
            licence = clone / "LICENSE"
            if not licence.is_file() or "MIT License" not in licence.read_text(encoding="utf-8"):
                raise Refused(f"{repo}: the MIT licence is gone or has changed")
            copy(licence, stage / "licenses" / name / "LICENSE")
            for src, dst in source["copy"].items():
                copy(clone / src, stage / dst)
            new[name] = {"repo": repo, "commit": commit}
            before = old.get(name, {}).get("commit")
            if before != commit:
                span = f"compare/{before}...{commit}" if before else f"commit/{commit}"
                changes.append(f"- {repo}: https://github.com/{repo}/{span}")
        names = check_skills(stage / "skills")
        if not changes:
            print("Already up to date.")
            return
        for folder in ("skills", "licenses"):
            shutil.rmtree(ROOT / folder, ignore_errors=True)
            shutil.copytree(stage / folder, ROOT / folder)
    LOCK.write_text(json.dumps(new, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Sync upstream skills\n\n" + "\n".join(changes) + f"\n\n{len(names)} skills in total.")


if __name__ == "__main__":
    try:
        if "--check" in sys.argv:
            print(f"{len(check_skills(ROOT / 'skills'))} skills are valid.")
        else:
            sync()
    except Refused as reason:
        sys.exit(f"Refused, nothing was changed: {reason}")
