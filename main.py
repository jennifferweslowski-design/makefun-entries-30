"""One-line recipe for the perfect bowl of ramen, to /output/entry.txt.

The gate allows 1 to 200 characters on a single line, and the brief
wants a recipe someone can actually cook tonight: how the broth is
built, the noodles and their timing, the seasoning, the toppings,
and one memorable trick. Mine is miso-dashi: a 20-minute simmer,
miso and soy whisked in off the boil, 90-second noodles, a
six-and-a-half-minute egg -- and a knob of butter melted on top at
the table, the Hokkaido trick that rounds the whole bowl out.
"""

import os

RECIPE = (
    "Simmer 1L dashi with ginger and garlic 20 min; whisk in 3 tbsp "
    "miso, 1 tbsp soy, 1 tsp sesame oil; boil noodles 90 sec, drain; top "
    "with a 6.5-min egg, scallions, chili oil, and butter melting last."
)


def main():
    assert 1 <= len(RECIPE) <= 200, len(RECIPE)
    assert "\n" not in RECIPE
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(RECIPE)
    print(len(RECIPE), "characters")


if __name__ == "__main__":
    main()
