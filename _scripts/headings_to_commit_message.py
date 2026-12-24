#!/usr/bin/env python3

import re
import sys
from pathlib import Path


H3_HEADER = re.compile(r"^[ \t]{0,3}###[ \t]+(.+?)[ \t]*#*[ \t]*$")


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {Path(sys.argv[0]).name} <markdown-file>", file=sys.stderr)
        return 2

    markdown_path = Path(sys.argv[1])
    try:
        content = markdown_path.read_text(encoding="utf-8")
    except OSError as error:
        print(f"Could not read {markdown_path}: {error}", file=sys.stderr)
        return 1

    headings = [
        match.group(1).strip()
        for line in content.splitlines()
        if (match := H3_HEADER.match(line))
    ]
    print(". ".join(headings[:-1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
