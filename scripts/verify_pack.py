#!/usr/bin/env python3
"""Validate hermes-epitome against agentskills.io and skill authoring quality rules."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"

MAX_SKILL_LINES = 500
MAX_DESC_CHARS = 1024
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def parse_frontmatter(text: str):
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    raw = text[4:end]
    body = text[end + 5 :]
    meta = {}
    for line in raw.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, body


def main() -> int:
    errors = []
    warnings = []
    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not skill_dirs:
        print("FAIL: No skill directories found under skills/")
        return 1

    total_skills = 0
    total_refs = 0

    for sdir in skill_dirs:
        skill_md = sdir / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"{sdir.name}: missing SKILL.md")
            continue

        total_skills += 1
        text = skill_md.read_text(encoding="utf-8")
        lines = text.splitlines()
        meta, body = parse_frontmatter(text)

        if meta is None:
            errors.append(f"{skill_md}: missing or malformed YAML frontmatter")
            continue

        name = meta.get("name", "")
        desc = meta.get("description", "")

        if not name:
            errors.append(f"{skill_md}: missing frontmatter 'name'")
        elif name != sdir.name:
            errors.append(f"{skill_md}: frontmatter name '{name}' != directory '{sdir.name}'")
        elif not NAME_RE.match(name) or len(name) > 64:
            errors.append(f"{skill_md}: invalid name '{name}'")

        if not desc:
            errors.append(f"{skill_md}: missing frontmatter 'description'")
        else:
            if len(desc) > MAX_DESC_CHARS:
                errors.append(f"{skill_md}: description too long ({len(desc)} > {MAX_DESC_CHARS})")
            if not desc.startswith("Use when "):
                errors.append(f"{skill_md}: description must start with 'Use when '")
            if re.search(r"\b(I |you |your )\b", desc, re.IGNORECASE):
                warnings.append(f"{skill_md}: description may not be strict third-person")

        if len(lines) > MAX_SKILL_LINES:
            errors.append(f"{skill_md}: exceeds {MAX_SKILL_LINES} lines ({len(lines)})")

        # Verify relative links resolve and are one level deep
        linked_refs = set()
        for target in LINK_RE.findall(body):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel = target.split("#", 1)[0]
            resolved = (sdir / rel).resolve()
            if not resolved.exists():
                errors.append(f"{skill_md}: broken relative link '{target}'")
            else:
                linked_refs.add(resolved)

        # Check all references/*.md files are linked, one-level-deep, and have Contents TOC if >100 lines
        refs_dir = sdir / "references"
        if refs_dir.exists():
            for ref in sorted(refs_dir.glob("*.md")):
                total_refs += 1
                if ref.resolve() not in linked_refs:
                    errors.append(f"{ref}: unlinked reference file (not linked from {skill_md.name})")
                ref_text = ref.read_text(encoding="utf-8")
                ref_lines = ref_text.splitlines()
                if len(ref_lines) > 100 and "## Contents" not in ref_text:
                    warnings.append(f"{ref}: >100 lines ({len(ref_lines)}L) without '## Contents' TOC")
                # Check for nested relative links to other .md files
                for nested in LINK_RE.findall(ref_text):
                    if not nested.startswith(("http://", "https://", "#")) and nested.endswith(".md"):
                        errors.append(f"{ref}: nested markdown link '{nested}' (keep references 1 level deep)")

    # Check Claude plugin manifests exist and parse as JSON
    import json
    for manifest in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
        p = ROOT / manifest
        if not p.exists():
            errors.append(f"Missing {manifest}")
        else:
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"Invalid JSON in {manifest}: {exc}")

    print(f"Checked {total_skills} skills and {total_refs} reference files.")
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"FAIL: {e}")

    if errors:
        print(f"\nValidation FAILED with {len(errors)} error(s).")
        return 1

    print("Validation PASSED (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
