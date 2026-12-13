"""Check common inline Markdown links and image paths on disk."""

import argparse
from itertools import chain
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
LINK = re.compile(r'(?<!\\)\[[^\]\n]*\]\(\s*(?:<([^<>]+)>|([^\s()]+))(?:\s+"[^"]*")?\s*\)')
REFERENCE = re.compile(
    r"""^ {0,3}\[(?!\^)[^\[\]]+\]:[ \t]*(?:<([^<>]+)>|([^\s<>]+))"""
    r"""(?:[ \t]+(?:"[^"]*"|'[^']*'|\([^()]*\)))?[ \t]*$"""
)


def missing_paths(document):
    fence = None
    for number, line in enumerate(document.read_text(encoding="utf-8").splitlines(), 1):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue

        references = REFERENCE.finditer(line)
        inline_links = LINK.finditer(INLINE_CODE.sub("", line))
        for match in chain(references, inline_links):
            destination = match[1] or match[2]
            if destination.startswith(("/", "#")):
                continue
            url = urlsplit(destination)
            if url.scheme or not url.path:
                continue
            path = unquote(url.path)
            if not (document.parent / path).exists():
                yield number, path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="Markdown file or directory to check")
    args = parser.parse_args()
    root = args.path
    if root.is_file() and root.suffix.lower() == ".md":
        documents = [root]
    elif root.is_dir():
        documents = sorted(
            path for path in root.rglob("*")
            if path.suffix.lower() == ".md"
            and not any(part.startswith(".") for part in path.relative_to(root).parts)
            and path.is_file()
        )
    else:
        parser.error("expected a Markdown file or an existing directory")

    status = 0
    for document in documents:
        try:
            for number, path in missing_paths(document):
                print(f"{document}:{number}: {path}")
                status = max(status, 1)
        except (OSError, ValueError) as error:
            print(f"{document}: {error}", file=sys.stderr)
            status = 2
    return status


if __name__ == "__main__":
    sys.exit(main())
