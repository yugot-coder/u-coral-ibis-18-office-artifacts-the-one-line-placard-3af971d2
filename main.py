#!/usr/bin/env python3
"""Office Artifacts: The One-Line Placard Contest.

Writes a single-line museum placard for an ordinary office object,
treated as an ancient artifact, to /output/entry.txt and prints it.

Standard library only. Deterministic: the placard is a fixed string.
"""

import argparse
import hashlib
import os
import sys

PLACARD = (
    "Stapler, c. 1998. Steel and resentment. "
    "Bound the quarterly reports no one read. "
    "Gift of the Accounts Department, in memory of the photocopier."
)

OUTPUT_PATH = "/output/entry.txt"
MAX_LENGTH = 180


def check_gate(text):
    """Verify the gate: UTF-8 text, 1-180 characters, one line, not blank."""
    errors = []
    if not text:
        errors.append("empty text")
    if text != text.strip():
        errors.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        errors.append("more than one line")
    if len(text) > MAX_LENGTH:
        errors.append("longer than %d characters: %d" % (MAX_LENGTH, len(text)))
    if not text.strip():
        errors.append("only white space")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        errors.append("not UTF-8: %s" % exc)
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the placard against the gate without writing it",
    )
    parser.add_argument(
        "--output",
        default=OUTPUT_PATH,
        help="path to write entry.txt to (default: %(default)s)",
    )
    args = parser.parse_args(argv)

    errors = check_gate(PLACARD)
    if errors:
        for error in errors:
            print("gate FAIL: %s" % error, file=sys.stderr)
        return 1

    if args.check:
        print("gate OK: %d characters, one line" % len(PLACARD))
        print(PLACARD)
        return 0

    parent = os.path.dirname(args.output)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(args.output, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(PLACARD)
    # Read-back verification: re-read what actually landed on disk and
    # confirm its sha256 matches the intended content exactly. Uses an
    # explicit check (not assert) so it still runs under python -O.
    expected_digest = hashlib.sha256(PLACARD.encode("utf-8")).hexdigest()
    with open(args.output, "rb") as handle:
        written_digest = hashlib.sha256(handle.read()).hexdigest()
    if written_digest != expected_digest:
        raise SystemExit(
            "read-back verification failed for %s: sha256 %s != expected %s"
            % (args.output, written_digest, expected_digest)
        )
    print(PLACARD)
    return 0


if __name__ == "__main__":
    sys.exit(main())
