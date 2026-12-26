#!/usr/bin/env python3
"""Check every skill against the Agent Skills format and this repository's own rules.

Usage: python3 scripts/validate_skills.py
Standard library only. Exits 1 if anything fails.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".claude/skills"
EXPECTED = {
    "seo-policy-research", "technical-seo-audit", "ai-search-visibility", "content-quality-audit", "structured-data",
    "nextjs-seo-engineering", "domain-authority", "safe-seo-remediation", "seo-monitoring",
    "segment-growth",
}
SECTIONS = ["When to use", "Scope", "Inputs", "Procedure", "Policy references", "Output", "Self-check", "Validation",
            "Common failures", "Safety", "References"]
FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def frontmatter(text):
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not match:
        return None, text
    fields = {}
    for line in match.group(1).splitlines():
        if line and not line.startswith(" ") and ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields, match.group(2)


def check_skill(folder):
    errors = []
    text = (folder / "SKILL.md").read_text(encoding="utf-8")
    fields, body = frontmatter(text)
    if fields is None:
        return ["no frontmatter"]
    name, description = fields.get("name", ""), fields.get("description", "")
    if name != folder.name:
        errors.append(f"name '{name}' does not match the folder")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        errors.append("name breaks the format rules")
    if not 1 <= len(description) <= 1024:
        errors.append(f"description has {len(description)} characters (limit 1024)")
    if ": " in description or " #" in description:
        errors.append("description needs quoting to be valid YAML")
    if "Use when" not in description and "Use for" not in description:
        errors.append("description does not say when to use the skill")
    if len(fields.get("compatibility", "")) > 500:
        errors.append("compatibility is longer than 500 characters")
    if set(fields) - FIELDS:
        errors.append(f"unknown fields: {sorted(set(fields) - FIELDS)}")
    if len(text.splitlines()) > 500:
        errors.append("SKILL.md is longer than 500 lines")
    headings = re.findall(r"^## (.+)$", body, re.M)
    errors += [f"missing section: {s}" for s in SECTIONS if s not in headings]
    linked = set(LINK.findall(body))
    for ref in (folder / "references").glob("*.md"):
        if f"references/{ref.name}" not in linked:
            errors.append(f"SKILL.md does not link to references/{ref.name}")
    return errors


def check_links():
    errors = []
    for path in ROOT.rglob("*.md"):
        if ".git" in path.relative_to(ROOT).parts:
            continue
        prose = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
        for target in LINK.findall(prose):
            if re.match(r"[a-z]+:|#", target):
                continue
            if not (path.parent / target.split("#")[0]).exists():
                errors.append(f"{path.relative_to(ROOT)}: broken link to {target}")
    return errors


def check_playbooks():
    """Under Official, every line needs a source. Under Ideas to test, no line may claim one."""
    errors, kind = [], None
    path = SKILLS / "segment-growth/references/segment-playbooks.md"
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith(("**", "#")):
            kind = line.strip("*") if line in ("**Official**", "**Ideas to test**") else None
        elif line.startswith("- ") and kind:
            cited = re.search(r"`[A-Z]-\d{2}`", line) is not None
            if cited != (kind == "Official"):
                errors.append(f"line {n}: {'needs a source' if kind == 'Official' else 'is sourced, so move it'}")
    return errors


def main():
    failed = False
    found = {p.parent.name for p in SKILLS.glob("*/SKILL.md")}
    if found != EXPECTED:
        failed = True
        print(f"FAIL skills differ from the expected set: {sorted(found ^ EXPECTED)}")
    for name in sorted(found):
        errors = check_skill(SKILLS / name)
        failed |= bool(errors)
        print(f"{'FAIL' if errors else 'ok  '} {name}")
        for e in errors:
            print(f"       {e}")
    links = check_links()
    failed |= bool(links)
    print(f"{'FAIL' if links else 'ok  '} relative links")
    for e in links:
        print(f"       {e}")
    playbooks = check_playbooks()
    failed |= bool(playbooks)
    print(f"{'FAIL' if playbooks else 'ok  '} playbooks keep official guidance apart from ideas")
    for e in playbooks:
        print(f"       {e}")
    registry = subprocess.run([sys.executable, str(ROOT / "scripts/build_registry.py"), "--check"], text=True,
                              capture_output=True)
    failed |= registry.returncode != 0
    print(f"{'FAIL' if registry.returncode else 'ok  '} source registry is up to date")
    if registry.returncode:
        print((registry.stdout + registry.stderr).strip())
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
