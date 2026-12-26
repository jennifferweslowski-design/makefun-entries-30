"""Funniest one-line world prediction for 2030, to /output/entry.txt.

The gate allows 1 to 180 characters of plain text. The prediction
stays in everyday life and lands as three small escalations: the
fridge orders the milk, the car reviews your driving out loud, and
the houseplants run a group chat about you that you are not in --
funny because each step is only slightly ahead of 2026.
"""

import os

PREDICTION = (
    "In 2030 your fridge orders the milk, your car gives your driving "
    "a star rating out loud to your passengers, and your houseplants "
    "have a group chat about you that you are not in."
)


def main():
    assert 1 <= len(PREDICTION) <= 180, len(PREDICTION)
    assert "\n" not in PREDICTION
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(PREDICTION)
    print(len(PREDICTION), "characters")


if __name__ == "__main__":
    main()
