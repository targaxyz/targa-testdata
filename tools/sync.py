#!/usr/bin/env python3
"""Copy the corpora from this repository into an implementation checkout.

    python3 tools/sync.py ../targa-links-rs            # copy
    python3 tools/sync.py ../targa-links-rs --check    # report drift, change nothing
    python3 tools/sync.py . --repo targa-links-rs --check

The destination paths come from targets.json, keyed by repository name. The
name is the checkout's directory name unless --repo gives it (in CI the
checkout directory is often named otherwise).

--check exits 1 when a file is missing, differs from this repository, or a
copied directory holds a file this repository does not; it prints each one.
Without --check, files are copied and stale files in a copied directory are
removed. Standard library only.
"""

import argparse
import filecmp
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIST_AT_MOST = 30


def pairs(files, checkout):
    """(source, destination) for every file, directories expanded."""
    for source, destination in files.items():
        src, dst = ROOT / source, checkout / destination
        if source.endswith("/"):
            for path in sorted(p for p in src.iterdir() if p.is_file()):
                yield path, dst / path.name
        else:
            yield src, dst


def stale(files, checkout):
    """Files in a copied destination directory with no counterpart here."""
    for source, destination in files.items():
        if not source.endswith("/"):
            continue
        dst = checkout / destination
        if dst.is_dir():
            names = {p.name for p in (ROOT / source).iterdir() if p.is_file()}
            yield from sorted(p for p in dst.iterdir() if p.is_file() and p.name not in names)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("checkout", type=pathlib.Path, help="path to the implementation repository")
    parser.add_argument("--repo", help="repository name in targets.json (default: the checkout's directory name)")
    parser.add_argument("--check", action="store_true", help="report drift and change nothing")
    args = parser.parse_args()

    checkout = args.checkout.resolve()
    name = args.repo or checkout.name
    targets = json.loads((ROOT / "targets.json").read_text(encoding="utf-8"))["repos"]
    if name not in targets:
        print(f"{name} is not in targets.json; known: {', '.join(targets)}", file=sys.stderr)
        return 2
    if not checkout.is_dir():
        print(f"{checkout} is not a directory", file=sys.stderr)
        return 2
    target = targets[name]
    if target["status"] != "active":
        print(f"note: {name} is {target['status']}: {target.get('note', '')}")
    files = target["files"]

    drift = []
    copied = 0
    for src, dst in pairs(files, checkout):
        rel = dst.relative_to(checkout)
        if not dst.is_file():
            drift.append(f"missing    {rel}")
        elif not filecmp.cmp(src, dst, shallow=False):
            drift.append(f"different  {rel}")
        else:
            continue
        if not args.check:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            copied += 1
    for extra in stale(files, checkout):
        drift.append(f"extra      {extra.relative_to(checkout)}")
        if not args.check:
            extra.unlink()

    shown = drift[:LIST_AT_MOST]
    if len(drift) > LIST_AT_MOST:
        shown.append(f"... and {len(drift) - LIST_AT_MOST} more")
    if args.check:
        if drift:
            print(f"{name}: {len(drift)} file(s) out of step with targa-testdata:")
            print("\n".join("  " + line for line in shown))
            print("run tools/sync.py from targa-testdata to update them")
            return 1
        print(f"{name}: in step with targa-testdata")
        return 0
    for line in shown:
        print(line.replace("missing   ", "added     ").replace("different ", "updated   ").replace("extra     ", "removed   "))
    print(f"{name}: {copied} file(s) copied" if drift else f"{name}: already in step")
    return 0


if __name__ == "__main__":
    sys.exit(main())
