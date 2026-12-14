#!/usr/bin/env python3
"""Print text in Unicode bold letters, for the headline of the post introduction.

LinkedIn has no bold formatting, so the headline uses the Unicode "mathematical sans-serif
bold" letters and digits. Punctuation and spaces stay as they are.

Run: python3 bold_text.py "Your Go structs are wasting memory!"
"""

import sys

STARTS = (("A", "Z", 0x1D5D4), ("a", "z", 0x1D5EE), ("0", "9", 0x1D7EC))


def bold(text):
    out = []
    for ch in text:
        for first, last, start in STARTS:
            if first <= ch <= last:
                ch = chr(start + ord(ch) - ord(first))
                break
        out.append(ch)
    return "".join(out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Give the headline as an argument.")
    print(bold(" ".join(sys.argv[1:])))
