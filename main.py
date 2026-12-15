#!/usr/bin/env python3
"""Friday-deploy one-liner entry writer.

Emits the joke as UTF-8 text at entry.txt inside the chosen output folder.
Only the folder's contents are emptied (the folder may be a mount point),
staging happens in that folder, and the final file lands with mode 0644.
No third-party imports, no network.
"""

import os
import shutil
import sys
import tempfile

JOKE = (
    "I deployed on Friday to save time; now my weekend has a pager, "
    "a rollback plan, and a group chat named 'quick fix'."
)
GATE_LIMIT = 140


def check_gate(text):
    """Enforce the sealed gate: 1-140 characters, real content, one line."""
    if not 1 <= len(text) <= GATE_LIMIT:
        raise ValueError("entry must be 1 to 140 characters")
    if not text.strip() or "\n" in text or "\r" in text:
        raise ValueError("entry must be one non-blank line")


def encoded_joke():
    check_gate(JOKE)
    return JOKE.encode("utf-8")


def empty_folder(folder):
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.unlink(path)


def write_entry(output, data):
    fd, staging = tempfile.mkstemp(dir=output, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(staging, 0o644)
        os.replace(staging, os.path.join(output, "entry.txt"))
    except BaseException:
        if os.path.exists(staging):
            os.unlink(staging)
        raise


def main(argv):
    output = argv[1] if len(argv) > 1 else "/output"
    os.makedirs(output, exist_ok=True)
    data = encoded_joke()
    empty_folder(output)
    write_entry(output, data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
