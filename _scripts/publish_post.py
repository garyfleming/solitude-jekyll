#!/usr/bin/env python3

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = Path(__file__).resolve().parent


def run(command, *, cwd=ROOT, capture_output=False):
    return subprocess.run(
        command,
        cwd=cwd,
        check=True,
        text=True,
        capture_output=capture_output,
    )


def main():
    if len(sys.argv) != 2:
        usage = f"Usage: {Path(sys.argv[0]).name} <draft-markdown-file>"
        print(usage, file=sys.stderr)
        return 2

    draft = Path(sys.argv[1]).expanduser().resolve()
    if draft.parent != ROOT / "_drafts":
        print(f"Draft must be in {ROOT / '_drafts'}: {draft}", file=sys.stderr)
        return 2

    run([sys.executable, SCRIPTS / "update_date.py", draft])

    promotion = run(
        [sys.executable, SCRIPTS / "promote.py", draft],
        capture_output=True,
    )
    sys.stdout.write(promotion.stdout)
    sys.stderr.write(promotion.stderr)
    sys.stdout.flush()
    sys.stderr.flush()
    moved_prefix = "Moved and renamed to "
    moved_paths = [
        line[len(moved_prefix):]
        for line in promotion.stdout.splitlines()
        if line.startswith(moved_prefix)
    ]
    if len(moved_paths) != 1:
        print("Could not determine the promoted post path.", file=sys.stderr)
        return 1

    post = Path(moved_paths[0]).resolve()
    try:
        relative_post = post.relative_to(ROOT)
    except ValueError:
        print(f"Promoted post is outside the repository: {post}", file=sys.stderr)
        return 1

    run(["bundle", "exec", "jekyll", "build"])

    message = run(
        [sys.executable, SCRIPTS / "headings_to_commit_message.py", post],
        capture_output=True,
    ).stdout.strip()
    if not message:
        print(
            "No commit message could be generated from the post's H3 headings.",
            file=sys.stderr,
        )
        return 1

    run(["git", "add", "--", str(relative_post)])
    run(["git", "commit", "--only", "-m", message, "--", str(relative_post)])
    run(["git", "push"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
