#!/usr/bin/env python3
"""Self-incriminating bug report, one line, published as entry.txt.

handwritten dec18

Flow: run the gate checks first (non-blank, single line, within the
character budget); only then touch the filesystem. The payload is
staged next to its destination, renamed into place, and verified by
reading it back. Destination directory: $MAKEFUN_OUTPUT_DIR or /output.
"""

import os
import sys

TEXT = "BUG: App deleted my files right after I clicked 'Delete all my files' and typed YES twice - please investigate urgently."
MAX_CHARS = 200


def validate(text, max_chars):
    """True when text may be published; prints the reason otherwise."""
    if not text.strip():
        print("gate: text is blank", file=sys.stderr)
        return False
    if text.count("\n") or text.count("\r"):
        print("gate: text is not a single line", file=sys.stderr)
        return False
    if len(text) > max_chars:
        print("gate: %d chars over the %d cap" % (len(text), max_chars),
              file=sys.stderr)
        return False
    return True


def write_entry(directory, content):
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "entry.txt")
    tmp_path = os.path.join(directory, "entry.txt.tmp")
    with open(tmp_path, "wb") as fh:
        fh.write(content.encode("utf-8"))
    os.chmod(tmp_path, 0o644)
    os.rename(tmp_path, path)
    return path


def main():
    if not validate(TEXT, MAX_CHARS):
        return 1
    content = TEXT + "\n"
    path = write_entry(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output",
                       content)
    with open(path, "rb") as fh:
        if fh.read().decode("utf-8") != content:
            print("error: readback mismatch", file=sys.stderr)
            return 1
    print("wrote %s (%d of %d characters)" % (path, len(TEXT), MAX_CHARS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
