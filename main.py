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
MIN_WORDS = 5
MAX_WORDS = 30
# The joke is built so the final word carries the twist; guard it by name
# so an accidental edit that moves or drops the punchline fails loudly.
EXPECTED_PUNCHLINE = "apologies"
SENTENCE_ENDERS = ".!?"
OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.txt"


def fail(reason):
    """Stop loudly instead of writing an entry the gate would reject."""
    raise SystemExit("invalid entry: " + reason)


def check_shape(text):
    """Length and surrounding-whitespace rules from the gate."""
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


def check_characters(text):
    """Only clean printable ASCII on a single line may be written."""
    newline = chr(10)
    carriage = chr(13)
    tab = chr(9)
    if newline in text or carriage in text or tab in text:
        fail("entry contains a newline or tab")
    for character in text:
        code = ord(character)
        if code < 32 or code > 126:
            fail("entry is not clean printable ASCII")


def check_sentence(text):
    """Exactly one sentence, closed by exactly one ending mark."""
    enders = [character for character in text if character in SENTENCE_ENDERS]
    if len(enders) != 1:
        fail("entry must be exactly one sentence with one ending mark")
    if text[-1] not in SENTENCE_ENDERS:
        fail("entry does not end with sentence punctuation")


def bare_word(word):
    """Lowercase a word and strip its sentence punctuation for checks."""
    return word.strip(SENTENCE_ENDERS + ",;:").lower()


def check_words(text):
    """Word-count, spacing, repetition, and punchline-position rules.

    A one-liner needs enough words to set up the twist but must stay
    punchy, no word may repeat back-to-back (a classic typo that kills
    timing), and the final word must be the authored punchline.
    """
    words = text.split(" ")
    if "" in words:
        fail("entry contains a double space")
    if len(words) < MIN_WORDS:
        fail("entry is too short to land as a one-liner")
    if len(words) > MAX_WORDS:
        fail("entry has too many words for a one-liner")
    bare = [bare_word(word) for word in words]
    for previous, current in zip(bare, bare[1:]):
        if previous == current:
            fail("entry repeats a word back-to-back: " + current)
    punchline = bare[-1]
    if not punchline.isalpha() or len(punchline) < 4:
        fail("entry does not end on a real punchline word")
    if punchline != EXPECTED_PUNCHLINE:
        fail("punchline moved: expected final word " + EXPECTED_PUNCHLINE)
    return words


def validate(text):
    """Check every hard rule of the bounty before anything is written."""
    check_shape(text)
    check_characters(text)
    check_sentence(text)
    check_words(text)
    return text


def write_exact(target, text):
    """Write the entry as raw UTF-8 bytes: no newline is ever appended."""
    payload = text.encode("utf-8")
    with open(target, "wb") as handle:
        handle.write(payload)
    return payload


def verify_written(target, payload):
    """Read the file back and demand a byte-for-byte match."""
    with open(target, "rb") as handle:
        on_disk = handle.read()
    if on_disk != payload:
        fail("written file does not match the validated entry")
    return len(on_disk)


def write_entry(text):
    """Write to /output/entry.txt, falling back to ./entry.txt locally.

    The primary location is the bounty gate path. The fallback exists
    only so a local run (where /output may be absent or unwritable)
    still produces an inspectable file; whichever path succeeds is
    read back and verified before it is reported.
    """
    primary = os.path.join(OUTPUT_DIR, OUTPUT_NAME)
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        payload = write_exact(primary, text)
        verify_written(primary, payload)
        return primary
    except OSError:
        fallback = os.path.join(os.getcwd(), OUTPUT_NAME)
        payload = write_exact(fallback, text)
        verify_written(fallback, payload)
        return fallback


def summarize(text, target):
    """One compact report: size in characters, bytes, and words."""
    return {
        "characters": len(text),
        "bytes": len(text.encode("utf-8")),
        "words": len(text.split(" ")),
        "punchline": bare_word(text.split(" ")[-1]),
        "written_to": target,
    }


def main():
    """Validate, write, verify, then report what landed on disk."""
    text = validate(ENTRY)
    target = write_entry(text)
    report = summarize(text, target)
    print(text)
    print("characters:", report["characters"])
    print("bytes:", report["bytes"])
    print("words:", report["words"])
    print("punchline:", report["punchline"])
    print("written to:", report["written_to"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
