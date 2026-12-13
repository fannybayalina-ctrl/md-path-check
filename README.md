# Markdown Path Check

Find broken relative file links and image paths after moving Markdown files.
The tool reads local files and prints each missing path with its source file and
line number. It works offline and requires Python 3.12 and no third-party packages.

```sh
python md_path_check.py README.md
python md_path_check.py docs
python -m unittest
```

Exit codes are 0 for no broken links, 1 for missing paths, and 2 for invalid input
or a read error. Directory scans skip hidden paths.

The checker handles single-line inline links and images, including percent-encoded
paths and destinations enclosed in angle brackets. It checks the file portion of
links to headings. Single-line reference definitions are checked at the
definition, including unused definitions. Heading IDs, remote URLs, absolute
paths, and multiline Markdown constructs are outside its scope. Fenced code
and single-line code spans are ignored. Assets supplied by a site generator or
theme can produce findings because the checker looks at the source tree.

## Field test: MkDocs 1.6.1

On 2026-12-13, we ran the checker against the 19 Markdown files in the
[`docs/` tree of MkDocs 1.6.1](https://github.com/mkdocs/mkdocs/tree/1.6.1/docs).
This was an independent test of the checker against a public snapshot.

```sh
curl --fail --location https://codeload.github.com/mkdocs/mkdocs/tar.gz/refs/tags/1.6.1 -o mkdocs.tar.gz
tar -xzf mkdocs.tar.gz
python md_path_check.py mkdocs-1.6.1/docs
```

The initial checker exited 0. The
[getting-started guide](https://github.com/mkdocs/mkdocs/blob/1.6.1/docs/getting-started.md#L131-L138)
uses reference-style links, which the initial checker skipped. The update
checks single-line definitions and adds a regression test for a missing
reference target.

The rerun exited 1 with one source-tree finding:
`docs/getting-started.md:138: img/favicon.ico`. The target is absent beside
the source document, but the
[MkDocs theme provides the favicon](https://github.com/mkdocs/mkdocs/blob/1.6.1/mkdocs/themes/mkdocs/img/favicon.ico).
This is a theme-provided asset, so the result does not establish an upstream
broken link. There were no other findings in this scan.
