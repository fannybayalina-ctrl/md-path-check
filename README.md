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
links to headings. Reference links, heading IDs, remote URLs, absolute paths,
and multiline Markdown constructs are outside its scope. Fenced code and
single-line code spans are ignored.
