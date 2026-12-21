"""Grandpa's Funniest One-Liner entry.

Output contract:
- Writes exactly one line of text (1-200 characters).
- The file contains no trailing newline and no padding.
- Destination is /output/entry.txt when the /output directory
  exists, otherwise ./entry.txt in the current directory.
- The program is deterministic, offline, and uses only the
  Python standard library.
"""

import os


def build_line():
    """Assemble the one-liner from its constituent fragments."""
    denial = "Tell your mother I did NOT fall asleep in the shed."
    excuse = "I was inspecting the inside of my eyelids."
    verdict = "The shed is very peaceful."
    signature = "- Grandpa"
    return " ".join([denial, excuse, verdict, signature])


def validate(line):
    """Check the output contract before anything is written.

    Beyond length and single-line shape, refuse any control
    character outright: ordinary printable text never needs
    them, and a stray one would quietly break the one-line
    promise even when it is not a newline. DEL counts too.
    """
    if not 1 <= len(line) <= 200:
        raise ValueError("line must be between 1 and 200 characters")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if line != line.strip():
        raise ValueError("line must not have leading or trailing padding")
    for char in line:
        code = ord(char)
        if code < 32 or code == 127:
            raise ValueError("line must not contain control characters")


def pick_destination():
    """Prefer the harness output folder, fall back to cwd."""
    folder = "/output" if os.path.isdir("/output") else "."
    return os.path.join(folder, "entry.txt")


def write_atomically(destination, line):
    """Persist the line so a reader never sees a half-written file.

    The bytes land in a scratch file beside the target first and
    are flushed to disk; only then does a rename swap that scratch
    file into place in one indivisible step. If anything goes
    wrong along the way the scratch file is swept up and the
    failure is re-raised with the destination named, so whoever
    runs this can tell exactly which path could not be written.
    """
    folder = os.path.dirname(os.path.abspath(destination))
    scratch = os.path.join(folder, ".entry.txt.partial")
    try:
        with open(scratch, "w", encoding="utf-8", newline="") as handle:
            handle.write(line)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(scratch, destination)
    except OSError as problem:
        try:
            os.unlink(scratch)
        except OSError:
            pass
        raise OSError(
            "could not write entry file at %s: %s" % (destination, problem)
        ) from problem


def main():
    line = build_line()
    validate(line)
    write_atomically(pick_destination(), line)


if __name__ == "__main__":
    main()
