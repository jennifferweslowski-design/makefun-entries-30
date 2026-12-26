"""The toaster's one-line excuse for burning breakfast, to /output/entry.txt.

The gate allows 1 to 160 characters, one line, in the toaster's own
first-person voice. The excuse is specific, not generic: the owner
dialled 'lightly golden' and then scrolled a phone for nine minutes,
so the toaster kept toasting out of loyalty -- and the crumb tray,
its long-suffering colleague, gets named in the punchline.
"""

import os

EXCUSE = (
    "You set 'lightly golden', then scrolled your phone 9 minutes; "
    "I toasted on out of loyalty, and the crumb tray, unemptied since "
    "March, is done covering for you."
)


def main():
    assert 1 <= len(EXCUSE) <= 160, len(EXCUSE)
    assert "\n" not in EXCUSE
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(EXCUSE)
    print(len(EXCUSE), "characters")


if __name__ == "__main__":
    main()
