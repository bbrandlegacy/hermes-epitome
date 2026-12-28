#!/usr/bin/env python3
"""Compile deterministic single-file web-UI digests from skills/ into dist/."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
DIST_DIR = ROOT / "dist"

SKILL_ORDER = [
    "using-hermes-agent",
    "installing-and-configuring-hermes",
    "integrating-hermes-gateways",
    "connecting-hermes-mcp-and-apis",
    "automating-hermes-workflows",
    "hardening-and-troubleshooting-hermes",
    "extending-hermes-with-plugins",
]

UPSTREAM_TOKENS_EST = 1_963_730


def strip_frontmatter(text: str) -> str:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5 :].lstrip("\n")
    return text


def build() -> None:
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    header = (
        "# Hermes Epitome — Distilled Hermes Agent v1.1.2 Knowledge Pack\n\n"
        "> Authoritative distillation of Nous Research's Hermes Agent v1.1.2 documentation "
        "(277 pages, ~1.96M tokens at `https://hermesagent.com/docs/llms-full.txt`).\n"
        "> Source repository: `https://github.com/bbrandlegacy/hermes-epitome`\n\n"
    )

    compact_parts = [header + "## Edition: Compact (All 7 Core Skills)\n\n"]
    complete_parts = [header + "## Edition: Complete (All 7 Core Skills + All 15 Deep References)\n\n"]

    for idx, slug in enumerate(SKILL_ORDER, 1):
        sdir = SKILLS_DIR / slug
        skill_body = strip_frontmatter((sdir / "SKILL.md").read_text(encoding="utf-8")).strip()
        section_hdr = f"---\n\n<!-- SKILL {idx}: {slug} -->\n\n"
        compact_parts.append(section_hdr + skill_body + "\n")
        complete_parts.append(section_hdr + skill_body + "\n")

        refs_dir = sdir / "references"
        if refs_dir.exists():
            for ref in sorted(refs_dir.glob("*.md")):
                ref_body = ref.read_text(encoding="utf-8").strip()
                complete_parts.append(
                    f"\n<!-- REFERENCE: {slug}/references/{ref.name} -->\n\n{ref_body}\n"
                )

    compact_text = "\n".join(compact_parts).strip() + "\n"
    complete_text = "\n".join(complete_parts).strip() + "\n"

    compact_out = DIST_DIR / "hermes-epitome-compact.md"
    complete_out = DIST_DIR / "hermes-epitome-complete.md"
    compact_out.write_text(compact_text, encoding="utf-8")
    complete_out.write_text(complete_text, encoding="utf-8")

    for path, content in ((compact_out, compact_text), (complete_out, complete_text)):
        chars = len(content)
        words = len(content.split())
        tok_est = chars // 4
        ratio = UPSTREAM_TOKENS_EST / max(tok_est, 1)
        print(
            f"{path.name:30s}: {chars:7,d} chars | {words:6,d} words | "
            f"~{tok_est:6,d} tokens ({ratio:5.1f}x smaller than llms-full.txt)"
        )


if __name__ == "__main__":
    build()
