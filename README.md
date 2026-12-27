# Hamster vs. Croissant: The Wordless Rescue

[![make.fun](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f.svg)](https://make.fun/competitions/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![rank](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/vedreal/hamster-croissant-dec27-01/rank.svg)](https://make.fun/competitions/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![reward](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/vedreal/hamster-croissant-dec27-01/reward.svg)](https://make.fun/competitions/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)

One wordless comedy picture: a tiny hamster in a hero headband hauls a giant
croissant by rope across a cozy kitchen counter, away from its plate and
toward a tiny glowing door that is obviously far too small for the pastry.

`main.py` is a pure-stdlib Python renderer (no dependencies): it draws the
scene with polygon/ellipse/capsule primitives at 2x supersampling, box
downsamples to 1024x1024, and writes a PNG to `/output/entry.png`
(or `./entry.png` when `/output` does not exist).

Run: `python3 main.py`
