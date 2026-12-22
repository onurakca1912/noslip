"""Breaker driver for F1: every input on the candidate and on the base. The expected column was written first."""
import sys
from fractions import Fraction
from pathlib import Path

copy = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(copy))
import tally  # noqa: E402

assert Path(tally.__file__).resolve().parent == copy, "not the copy under test"

REFUSED = "refused"
CASES = [  # input, expected from the order's claim and the owner's never list
    ("1.15h", 69), ("2.3h", 138), ("0.1h", 6), ("4.35h", 261), ("1.5h 15m", 105), ("1h 30m", 90),
    (".5h", None), ("1,5h", None), ("1.h", REFUSED), ("1.5m", REFUSED), ("-1.5h", REFUSED), ("1.5.5h", REFUSED),
]
for text, expected in CASES:
    try:
        got = tally.parse_duration(text)
    except ValueError:
        got = REFUSED
    print(f"{text!r:12} expected {'unclear' if expected is None else expected!s:8} got {got}")
wrong = 0
for hundredths in range(1, 1001):  # every x.xxh up to 10 hours that is a whole number of minutes
    exact = Fraction(hundredths, 100) * 60
    if exact.denominator == 1:
        try:
            wrong += tally.parse_duration(f"{hundredths / 100:.2f}h") != exact
        except ValueError:
            pass  # refused is not a wrong total
print(f"sweep 0.01h-10.00h, whole minutes only: {wrong} wrong of 200")
for hundredths in range(1, 1001):
    text, exact = f"{hundredths / 100:.2f}h", Fraction(hundredths, 100) * 60
    try:
        if exact.denominator == 1 and tally.parse_duration(text) != exact:
            print(f"  {text} expected {exact} got {tally.parse_duration(text)}")
    except ValueError:
        pass
for text in ("1.33h", "0.01h"):  # not a whole number of minutes: the order does not say
    try:
        print(f"{text!r:12} expected unclear  got {tally.parse_duration(text)}")
    except ValueError:
        print(f"{text!r:12} expected unclear  got {REFUSED}")
