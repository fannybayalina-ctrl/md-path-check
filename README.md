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

## GitHub Actions pilot: Docsify v4.13.1

The [Docsify pilot](.github/workflows/docsify-pilot.yml) runs the unit tests,
downloads the public Docsify archive, verifies its SHA-256, and scans the
24 Markdown files under [`docs/`](https://github.com/docsifyjs/docsify/tree/v4.13.1/docs).
On 2026-12-13, the [GitHub-hosted run](https://github.com/fannybayalina-ctrl/md-path-check/actions/runs/49140555022)
passed on Ubuntu 24.04. It verifies the precise baseline and then removes
`quickstart.md` in a temporary copy to prove a newly broken link is reported.

There are seven baseline source-path findings. Five omit the `.md` suffix
(`themes`, `plugins`, `configuration` twice, and `awesome`). The first three
names have matching Markdown files. Docsify maps `awesome` and `changelog`
to remote Markdown through
[aliases in `docs/index.html`](https://github.com/docsifyjs/docsify/blob/v4.13.1/docs/index.html#L67-L75),
which also accounts for the two sidebar findings. These are Docsify routing
conventions, not confirmed broken links. This test ran in this repository's
Actions against a public Docsify snapshot. Docsify has not adopted the checker.

### Try it in a documentation repository

Save this as `.github/workflows/markdown-paths.yml`. It checks literal relative
paths in `docs/` and fails if any are missing. Change `docs/` to match your
documentation directory. Sites with generated assets or custom routing can
first use the pilot as an example of reviewing a known baseline.

```yaml
name: Markdown paths

on: [pull_request, workflow_dispatch]

permissions:
  contents: read

jobs:
  check:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v6
        with:
          persist-credentials: false
      - name: Check local Markdown paths
        env:
          CHECKER_REF: a9198e9b5bbdcce37614a295f2d9a567fe46279f
        run: |
          checker="$(mktemp)"
          trap 'rm -f -- "$checker"' EXIT
          curl --fail --silent --show-error --location --max-time 45 \
            "https://raw.githubusercontent.com/fannybayalina-ctrl/md-path-check/${CHECKER_REF}/md_path_check.py" \
            -o "$checker"
          python3.12 -B "$checker" docs/
```
