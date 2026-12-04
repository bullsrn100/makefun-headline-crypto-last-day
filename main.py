#!/usr/bin/env python3
"""Write the newspaper headline from crypto's last day to /output/entry.txt.

One line, 1-200 UTF-8 characters, no network, deterministic.
The headline leans on the running joke that crypto has been declared
dead hundreds of times before -- this time the obituary sticks.
"""

import hashlib
import os
import sys
import tempfile

HEADLINE = "CRYPTO DECLARED DEAD FOR 417TH TIME; THIS TIME, EVEN THE DOCTORS AGREE"


def gate(text):
    """Mirror the sealed scorer's gate: 1-200 UTF-8 chars, not blank."""
    data = text.encode("utf-8")
    if not 1 <= len(text) <= 200:
        raise SystemExit("gate failed: length %d outside 1-200" % len(text))
    if not text.strip():
        raise SystemExit("gate failed: entry is only whitespace")
    if "\n" in text or "\r" in text:
        raise SystemExit("gate failed: entry must be a single line")
    return data


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    data = gate(HEADLINE)
    target = os.path.join(out_dir, "entry.txt")
    fd, staging = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        written = open(staging, "rb").read()
        if written != data:
            raise SystemExit("verify failed: staged bytes differ")
        os.replace(staging, target)
        # mkstemp leaves mode 0600; the grader runs as another user, so
        # the delivered file must be readable by others.
        os.chmod(target, 0o644)
    finally:
        if os.path.exists(staging):
            os.unlink(staging)
    final = open(target, "rb").read()
    if final != data:
        raise SystemExit("verify failed: final bytes differ")
    mode = os.stat(target).st_mode & 0o777
    if mode & 0o004 == 0:
        raise SystemExit("verify failed: output not world-readable (mode %o)" % mode)
    digest = hashlib.sha256(final).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (target, len(final), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
