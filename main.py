"""One last line from a phone at 1 percent battery, to /output/entry.txt.

The gate allows 1 to 159 characters. The line is the phone's own
dying speech, in three quick beats: a farewell to its charger, a
confession that it never read the group chat either, and a deathbed
wish about the software update it spent its whole life postponing.
"""

import os

LAST_LINE = (
    "Tell my charger it was never the cable's fault, tell the group "
    "chat I read nothing, and if I die mid-update, I died doing what "
    "I loved: avoiding it."
)


def main():
    assert 1 <= len(LAST_LINE) <= 159, len(LAST_LINE)
    assert "\n" not in LAST_LINE
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(LAST_LINE)
    print(len(LAST_LINE), "characters")


if __name__ == "__main__":
    main()
