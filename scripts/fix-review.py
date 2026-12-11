
#!/usr/bin/env python3
"""Apply the remaining kumo-os-ui release-readiness review fixes."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PUBLIC_PACKAGES = [
    ("cli", "Command-line app installer."),
    ("icons", "License-vetted application icon components."),
    ("example-apps", "Example applications distributed through the app registry."),
]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def write(path, content, check, changed):
    target = ROOT / path
    old = target.read_text(encoding="utf-8")

    if old == content:
        return

    changed.append(path)
    if not check:
        target.write_text(content, encoding="utf-8")


def replace_once(content, old, new, path):
    count = content.count(old)
    if count == 0:
        if new in content:
            return content
        raise RuntimeError(f"{path}: expected text not found:\n{old}")
    if count != 1:
        raise RuntimeError(f"{path}: expected exactly one occurrence, found {count}")
    return content.replace(old, new, 1)


def update_readme():
    path = "README.md"
    content = read(path)

    rows = [
        (
            "| `@kumo-group/os-ui-cli`",
            "| `@kumo-group/os-ui-cli` | Command-line installer for registry apps. |",
        ),
        (
            "| `@kumo-group/os-ui-icons`",
            "| `@kumo-group/os-ui-icons` | License-vetted application icon components. |",
        ),
        (
            "| `@kumo-group/os-ui-example-apps`",
            "| `@kumo-group/os-ui-example-apps` | Example applications distributed through the registry. |",
        ),
    ]

    # Insert the missing package rows immediately after the desktop package.
    anchor = next(
        (
            line
            for line in content.splitlines()
            if line.startswith("| `@kumo-group/os-ui-desktop`")
        ),
        None,
    )
    if anchor is None:
        raise RuntimeError("README.md: desktop package table row not found")

    lines = content.splitlines()
    existing = set(lines)
    additions = [row for marker, row in rows if not any(
        line.startswith(marker) for line in lines
    )]

    if additions:
        index = lines.index(anchor) + 1
        lines[index:index] = additions
        content = "\n".join(lines) + "\n"

    content = replace_once(
        content,
        "All five packages ship dual ESM/CJS bundles + TypeScript declarations via `tsup`.",
        "All eight public packages ship their intended build outputs. "
        "The library packages ship dual ESM/CJS bundles + TypeScript declarations via `tsup`.",
        path,
    )

    content = replace_once(
        content,
        "CI runs typecheck + test + build on every push (`.github/workflows/ci.yml`); "
        "the docs deploy to GitHub Pages from `main` (`.github/workflows/docs.yml`).",
        "CI runs format, lint, typecheck, test, and build on pushes to `master` "
        "and on pull requests (`.github/workflows/ci.yml`); the docs deploy to "
        "GitHub Pages from `master` (`.github/workflows/docs.yml`).",
        path,
    )

    return content


def update_changelog():
    path = "apps/docs/src/content/docs/changelog.mdx"
    content = read(path)

    content = replace_once(
        content,
        "- **CI** at `.github/workflows/ci.yml`: typecheck, test, build on every push and PR.",
        "- **CI** at `.github/workflows/ci.yml`: format, lint, typecheck, test, and build "
        "on pushes to `master` and on pull requests.",
        path,
    )

    content = replace_once(
        content,
        "- **Pages deploy** at `.github/workflows/docs.yml`: auto-deploys `apps/docs` on push to main.",
        "- **Pages deploy** at `.github/workflows/docs.yml`: auto-deploys `apps/docs` "
        "on push to `master`.",
        path,
    )

    return content


def update_root_package():
    path = "package.json"
    data = json.loads(read(path))

    scripts = data.setdefault("scripts", {})
    command = "pnpm build && pnpm -r publish --access public"

    existing = scripts.get("release:publish")
    if existing is not None and existing != command:
        raise RuntimeError(
            "package.json: release:publish already exists with a different command; "
            "please review it manually."
        )

    scripts["release:publish"] = command
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check whether changes are needed without writing files.",
    )
    args = parser.parse_args()

    changed = []

    updates = {
        "README.md": update_readme(),
        "apps/docs/src/content/docs/changelog.mdx": update_changelog(),
        "package.json": update_root_package(),
    }

    for path, content in updates.items():
        write(path, content, args.check, changed)

    if not changed:
        print("No changes needed.")
        return 0

    if args.check:
        print("The following files need updates:")
        for path in changed:
            print(f"  {path}")
        return 1

    print("Updated files:")
    for path in changed:
        print(f"  {path}")

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
