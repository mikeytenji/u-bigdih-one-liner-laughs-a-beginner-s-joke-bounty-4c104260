"""One-Liner Laughs entry writer.

The whole joke lives in one constant below. This program validates that
constant against the bounty gate (one short sentence, 1-200 characters,
real text, clean ASCII, no interior newline) and then writes it, exactly
as authored, to /output/entry.txt. When /output cannot be written, for
example during a local test run, it falls back to ./entry.txt so the
result can still be inspected.
"""

import os
import sys

# The final one-liner, chosen by an internal pairwise tournament over
# twenty-eight original candidates. The contrast between one perfect
# cube and eleven tiny apologies is the twist, and the last word is
# the punchline, so nothing may be added after it.
ENTRY = "My ice tray gave me one perfect cube and eleven tiny apologies."

MIN_LENGTH = 1
MAX_LENGTH = 200
SENTENCE_ENDERS = ".!?"
OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.txt"


def fail(reason):
    """Stop loudly instead of writing an entry the gate would reject."""
    raise SystemExit("invalid entry: " + reason)


def validate(text):
    """Check every hard rule of the bounty before anything is written."""
    if not isinstance(text, str):
        fail("entry is not text")
    if len(text) < MIN_LENGTH:
        fail("entry is empty")
    if len(text) > MAX_LENGTH:
        fail("entry is longer than 200 characters")
    if text.strip() == "":
        fail("entry is only whitespace")
    if text != text.strip():
        fail("entry has leading or trailing whitespace")
    newline = chr(10)
    carriage = chr(13)
    tab = chr(9)
    if newline in text or carriage in text or tab in text:
        fail("entry contains a newline or tab")
    for character in text:
        code = ord(character)
        if code < 32 or code > 126:
            fail("entry is not clean printable ASCII")
    enders = [character for character in text if character in SENTENCE_ENDERS]
    if len(enders) != 1:
        fail("entry must be exactly one sentence with one ending mark")
    if text[-1] not in SENTENCE_ENDERS:
        fail("entry does not end with sentence punctuation")
    words = text.split(" ")
    if len(words) < 3:
        fail("entry is too short to land as a one-liner")
    if "" in words:
        fail("entry contains a double space")
    return text


def write_entry(text):
    """Write to /output/entry.txt, falling back to ./entry.txt locally."""
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        target = os.path.join(OUTPUT_DIR, OUTPUT_NAME)
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(text)
        return target
    except OSError:
        target = os.path.join(os.getcwd(), OUTPUT_NAME)
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(text)
        return target


def main():
    """Validate, write, then report what landed on disk."""
    text = validate(ENTRY)
    target = write_entry(text)
    byte_count = len(text.encode("utf-8"))
    print(text)
    print("characters:", len(text))
    print("bytes:", byte_count)
    print("written to:", target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
