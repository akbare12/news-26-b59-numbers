# news-26-b59-numbers — World News, Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b59-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b59-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026** —
50 stories in the V57 layout: masthead + DATE CHECK, a full-width Macy's
hero band (art left, text right), Hormuz and tariffs as two half-width
hero cards side by side, 10 numbered story cards (2×5), a world map with
12 lon/lat pins, ALSO in 3 columns, then a timeline and footer.

## The day in three heroes

1. **[C] Macy's 100th Thanksgiving Parade postponed** — the first weather
   postponement in the parade's history. A huge East Coast storm brings
   60 mph gusts; balloons stay grounded under NYC's wind safety rule.
   Back Saturday 28 Nov, 08:30 ET. Philadelphia's parade is cancelled
   in the same storm.
2. **[CL] Hormuz: IRGC claims 2 tankers hit by mines** — one a supertanker
   carrying over 2 million barrels. UKMTO confirms a projectile blast
   near a tanker 50 nm west of Dubai; crews safe. Brent $93.8, +0.9%.
3. **[C] Trump tariffs: markets rebound** — new tariffs on 14 partners
   (China 20%, EU 15%) will not stack on July's rates, so Europe and
   Asia rally; STOXX 600 +1.6%. Wall Street shut for Thanksgiving.

## How it is built

- `gen.py` (Pillow, build-time only) renders `entry.png`. Every string is
  measured with PIL font metrics and asserted to fit its column — nothing
  is silently truncated, no divider line cuts any text, and every map pin
  sits on its real lon/lat with its label clear of every dot.
- `main.py` (standard library only) copies the committed `entry.png` to
  `MAKEFUN_OUTPUT_DIR/entry.png`, byte for byte, and verifies the copy
  (PNG signature, 1 MiB cap, 1024×1024 cap, matching sha256).
- Tags: `[C]` CONFIRMED · `[R]` REPORTED · `[CL]` CLAIM — the legend is
  printed in the image footer. Events from 25 Nov (SpaceX Starmind FCC
  approval, Saudi missile shoot-down) are marked `[CL]` + "25 NOV".
  The 10 numbered cards cover Gaza, Kyiv, Bogor, Netanyahu, North Korea,
  SpaceX, UK migration, the Russian budget, the Bangkok oil depot, and
  the German synagogue-plot arrests; the map pins point at New York,
  Hormuz, Beijing, Gaza, Kyiv, Bogor, London, Moscow, Bangkok, Cologne,
  Pyongyang, and Riyadh.

## Verification

- `entry.png`: 1024×1024 px, 191251 bytes
- sha256: `88134743c60212be9ee14905320ee34229404a60dacd737b2dee32f3706c1bf3`
- stdlib-venv sim: PASS (venv without Pillow, different cwd, read-only
  repo copy, empty output dir — exit 0, sha256 matches)
- Layout asserts in `gen.py`: 1498 passed (fit, pin spacing ≥18 px,
  label placement, WHY IT MATTERS above the stat bar, distinct-story scan,
  art-label ink bboxes fully inside their art boxes)

## Sources

Reuters, AP, BBC, CNN, UKMTO, ONS, KCNA — as credited in the image footer.
