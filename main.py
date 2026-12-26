"""Funniest one-line review of my own life in 2026, to /output/entry.txt.

The gate allows 1 to 200 characters on one line. The line is written
as a film critic's one-star notice: the promised glow-up never
arrived, and the evidence is specific -- screenshots of strangers'
breakfasts, a gym membership used as a bookmark, and the same
season-finale line for the fourth year running.
"""

import os

REVIEW = (
    "One star. Promised a glow-up, I got 214 breakfast screenshots, "
    "a gym membership used as a bookmark, and a finale "
    "whispering 'new year, new me' - renewed for a fifth season "
    "nobody asked for."
)


def main():
    assert 1 <= len(REVIEW) <= 200, len(REVIEW)
    assert "\n" not in REVIEW
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(REVIEW)
    print(len(REVIEW), "characters")


if __name__ == "__main__":
    main()
