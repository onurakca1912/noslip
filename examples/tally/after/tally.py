"""Adds up a time sheet: one entry per line, a duration and then what it was for.

    python tally.py sheet.txt
"""

import re
import sys

DURATION = re.compile(r"(?:(\d+(?:\.\d+)?)h)?\s*(?:(\d+)m)?")


def parse_duration(text):
    """Minutes in '2h', '1.5h', '45m' or '1h 30m'."""
    m = DURATION.fullmatch(text.strip())
    if not m or not m.group():
        raise ValueError(f"not a duration: {text!r}")
    return round(float(m.group(1) or 0) * 60) + int(m.group(2) or 0)


def total(lines):
    """Minutes over all entries; the duration ends at the first ':'."""
    return sum(parse_duration(line.split(":", 1)[0]) for line in lines if line.strip())


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as sheet:
        minutes = total(sheet)
    print(f"{minutes // 60}h {minutes % 60}m")
