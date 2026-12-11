
#!/usr/bin/env python3
"""Rename kumo-os-ui to Kumo OS UI and prepare npm packages for publishing."""

from __future__ import annotations

import argparse
import difflib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

OLD_SCOPE = "@kumo-os-ui/"
NEW_SCOPE = "@kumo-group/os-ui-"

REPOSITORY = "https://github.com/kumo-group/kumo-os-ui"
GIT_REPOSITORY = "git+https://github.com/kumo-group/kumo-os-ui.git"

PACKAGE_NAMES = {
    "@kumo-group/os-ui-core": "@kumo-group/os-ui-core",
    "@kumo-group/os-ui-desktop": "@kumo-group/os-ui-desktop",
    "@kumo-group/os-ui-cli": "@kumo-group/os-ui-cli",
    "@kumo-group/os-ui-icons": "@kumo-group/os-ui-icons",
    "@kumo-group/os-ui-example-apps": "@kumo-group/os-ui-example-apps",
    "@kumo-group/os-ui-theme-macos": "@kumo-group/os-ui-theme-macos",
    "@kumo-group/os-ui-theme-windows": "@kumo-group/os-ui-theme-windows",
    "@kumo-group/os-ui-theme-ubuntu": "@kumo-group/os-ui-theme-ubuntu",
}

PUBLISHABLE = set(PACKAGE_NAMES.values())

SKIP_DIRS = {
    ".git",
    ".next",
    ".turbo",
    "node_modules",
    "dist",
    "build",
    "coverage",
    ".pnpm-store",
}

SKIP_FILES = {
    "pnpm-lock.yaml",
    "package-lock.json",
    "yarn.lock",
}

TEXT_SUFFIXES = {
    ".json", ".jsonc", ".yaml", ".yml", ".toml",
    ".md", ".mdx", ".txt",
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".css", ".scss", ".html", ".svg",
    ".sh", ".py", ".go", ".rs",
    ".xml", ".properties", ".env", ".gitignore",
}


def replace_text(content: str) -> str:
    # Replace scoped package names first.
    for old, new in PACKAGE_NAMES.items():
        content = content.replace(old, new)

    content = content.replace(
        "https://github.com/kumo-group/kumo-os-ui#readme",
        REPOSITORY + "#readme",
    )
    content = content.replace(
        "git+https://github.com/kumo-group/kumo-os-ui.git",
        GIT_REPOSITORY,
    )
    content = content.replace(
        "https://github.com/kumo-group/kumo-os-ui",
        REPOSITORY,
    )
    content = content.replace("kumo-os-ui", "kumo-os-ui")
    return content


def update_package_json(path: Path, content: str) -> str:
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        return content

    if not isinstance(data, dict):
        return content

    changed = False

    old_name = data.get("name")
    if old_name == "kumo-os-ui":
        data["name"] = "kumo-os-ui"
        changed = True
    elif old_name in PACKAGE_NAMES:
        data["name"] = PACKAGE_NAMES[old_name]
        changed = True

    if "version" in data:
        if data["version"] != "0.1.0":
            data["version"] = "0.1.0"
            changed = True

    name = data.get("name")

    # Root project remains private.
    if path == ROOT / "package.json":
        if data.get("private") is not True:
            data["private"] = True
            changed = True

    # Only the eight intended packages are publishable.
    elif name in PUBLISHABLE:
        if data.get("private") is not False:
            data["private"] = False
            changed = True

        publish_config = data.setdefault("publishConfig", {})
        if publish_config.get("registry") != "https://registry.npmjs.org/":
            publish_config["registry"] = "https://registry.npmjs.org/"
            changed = True
        if publish_config.get("access") != "public":
            publish_config["access"] = "public"
            changed = True

    # Keep demo and other internal packages private.
    elif path.parent.name == "demo":
        if data.get("private") is not True:
            data["private"] = True
            changed = True

    # Update repository metadata.
    repository = data.get("repository")
    if isinstance(repository, dict):
        if repository.get("url") != GIT_REPOSITORY:
            repository["url"] = GIT_REPOSITORY
            changed = True
    elif isinstance(repository, str):
        if repository != GIT_REPOSITORY:
            data["repository"] = GIT_REPOSITORY
            changed = True

    if data.get("homepage", "").startswith(
        "https://github.com/kumo-group/kumo-os-ui#readme"
    ):
        data["homepage"] = REPOSITORY + "#readme"
        changed = True

    # Rename the CLI executable.
    bin_config = data.get("bin")
    if isinstance(bin_config, dict) and "kumo-os-ui" in bin_config:
        bin_config["kumo-os-ui"] = bin_config.pop("kumo-os-ui")
        changed = True

    if not changed:
        return content

    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def iter_files():
    for current, dirs, files in os.walk(ROOT):
        dirs[:] = [
            d for d in dirs
            if d not in SKIP_DIRS
        ]

        for filename in files:
            path = Path(current) / filename

            if filename in SKIP_FILES:
                continue

            if path.suffix.lower() not in TEXT_SUFFIXES:
                continue

            yield path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--write",
        action="store_true",
        help="Apply changes. Without this option, only preview.",
    )
    args = parser.parse_args()

    changed_files = []

    for path in iter_files():
        try:
            original = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        updated = replace_text(original)

        if path.name == "package.json":
            updated = update_package_json(path, updated)

        if updated == original:
            continue

        changed_files.append(path)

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
    print(f"Files to change: {len(changed_files)}")

    if args.write:
        print("Changes applied.")
    else:
        print("Preview only. Run with --write to apply.")


if __name__ == "__main__":
    main()
