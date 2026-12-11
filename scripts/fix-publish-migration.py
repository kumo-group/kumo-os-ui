
#!/usr/bin/env python3
"""Fix package scope, workspace aliases, and docs links after the Kumo migration."""

from __future__ import annotations

import argparse
import difflib
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REPLACEMENTS = (
    ("@kumo-group/os-ui-", "@kumo-group/os-ui-"),
    ("@kumo-group/os-ui-", "@kumo-group/os-ui-"),
    ("kumo-group/kumo-os-ui", "kumo-group/kumo-os-ui"),
    ("kumo-os-ui", "kumo-os-ui"),
)

DOCS_SITE = "https://kumo-group.github.io/kumo-os-ui"

TEXT_SUFFIXES = {
    ".astro", ".md", ".mdx", ".txt",
    ".json", ".jsonc", ".yaml", ".yml", ".toml",
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".css", ".scss", ".html", ".svg",
    ".sh", ".py", ".go", ".rs",
    ".xml", ".properties", ".env",
}

SKIP_DIRS = {
    ".git", ".next", ".turbo", "node_modules",
    "dist", "build", "coverage", ".pnpm-store",
}

SKIP_FILES = {
    "pnpm-lock.yaml",
    "package-lock.json",
    "yarn.lock",
}

OBSOLETE_SCRIPT = ROOT / "scripts" / "rename-project.py"


def replace_content(path: Path, content: str) -> str:
    for old, new in REPLACEMENTS:
        content = content.replace(old, new)

    # GitHub Pages site URL belongs to the Kumo organization now.
    if path.name == "astro.config.mjs":
        content = content.replace(
            'process.env.ASTRO_SITE ?? "https://saschb2b.github.io"',
            'process.env.ASTRO_SITE ?? "https://kumo-group.github.io"',
        )

    # README documentation links must point to the deployed docs site.
    if path == ROOT / "README.md":
        content = re.sub(
            r"https://github\.com/kumo-group/kumo-os-ui#readme/?"
            r"([A-Za-z0-9_./-]*)",
            lambda m: DOCS_SITE + "/" + m.group(1).lstrip("/"),
            content,
        )

    return content


def iter_files():
    for current, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]

        for filename in files:
            path = Path(current) / filename

            if filename in SKIP_FILES:
                continue

            if path.suffix.lower() in TEXT_SUFFIXES:
                yield path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--write",
        action="store_true",
        help="Apply changes. Without this option, only preview.",
    )
    args = parser.parse_args()

    changed = []

    for path in iter_files():
        try:
            original = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue

        updated = replace_content(path, original)

        if updated == original:
            continue

        changed.append(path)

        relative = path.relative_to(ROOT)
        print(f"\n--- {relative} ---")

        diff = difflib.unified_diff(
            original.splitlines(),
            updated.splitlines(),
            fromfile=str(relative),
            tofile=str(relative),
            lineterm="",
        )
        for line in diff:
            print(line)

        if args.write:
            path.write_text(updated, encoding="utf-8")

    print("\n----------------------------------------")
    print(f"Files changed: {len(changed)}")

    if args.write:
        # The previous rename script contains identity mappings and no-op
        # replacements. Remove it to avoid retaining a misleading script.
        if OBSOLETE_SCRIPT.exists():
            OBSOLETE_SCRIPT.unlink()
            print("Removed obsolete scripts/rename-project.py")

        print("Changes applied.")
    else:
        print("Preview only. Run with --write to apply.")


if __name__ == "__main__":
    main()
