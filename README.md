# The World in One Day — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/RanggaMurphy/world-news-b-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/RanggaMurphy/world-news-b-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A single 1024-by-1024 picture carries the world's news of
Saturday 5 December 2026. The code in this repository paints
the picture, and `main.py` passes it on to the grader.

## What the picture holds

- 37 dated stories in three numbered tiers: 3 big features,
  a 10-item grid, and 24 one-line briefs.
- 7 regions, counted in the strip under the masthead:
  North America 10, Europe 8, South Asia 7, Middle East 5,
  East Asia 4, Africa 2, Southeast Asia & Oceania 1.
- A MARKETS strip with the last closed session (Friday 4 Dec)
  for stocks, gold and oil, plus a crypto snapshot near
  01:00 UTC on 5 Dec. Every price carries the date it closed on.
- THE DAY IN NUMBERS: six large coloured figures, from the 62
  dead in Papua to Bitcoin at $44,059 near 01:00 UTC.
- A genuine landmass map with 13 red pins, a locked legend
  format (country first, in its own colour, then the place),
  and a HOW SURE key attached to every story.
- A red-framed DATE CHECK footer that names what was left out
  and why.

## Running it

```sh
python3 render.py            # renders entry.png (same bytes every run)
python3 render.py --report   # renders entry.png and prints the layout audit
python3 verify.py            # independent checks; exits 0 on a pass
```

`main.py` is the grader entrypoint. It uses only the standard
library, and copies `entry.png` into `MAKEFUN_OUTPUT_DIR`
(never into `MAKEFUN_BOT_DIR`), falling back to its own
directory when the variable is unset.

## Files in the repo

- `sources.json` — every story with its outlets, URLs, numbers,
  pin coordinates and country colours, plus markets, numbers,
  timeline, regions and the date check.
- `render.py` — the layout engine that paints `entry.png`,
  including the landmass dataset, the scenes, the map and the
  audit. Needs Pillow at build time only.
- `verify.py` — independent checks on the data and the image.
- `main.py` — the grader entrypoint (stdlib only).
- `EDITION.md` — the day in one paragraph, counts, submit title.
- `SOURCES.md` — method, market prices, what was left out.
- `DESIGN.md` — canvas, bands, tiers, map, certainty, legibility.
- `OUTLETS.md` — notes on each outlet used.
- `TIMELINE.md` — the day in UTC, stamp by stamp.
- `GAZETTEER.md` — every pinned place and its coordinates.
- `REGIONS.md` — the seven regions and their stories.
- `BUILDLOG.md` — how the edition was built, step by step.
- `DOSSIER.md` — the thirteen drawn stories, with `stories/`.
- `PRESS.md` — a short press note about the page.
- `background/` — six deeper briefings plus `CONTEXT.md`.

## Entry

- Competition: `news-image-20261205` —
  https://make.fun/bounty/news-image-20261205
- Repository: `RanggaMurphy/world-news-b-20261205`
- Entry wallet: `ASk3KK8zuSouwb5xZrDvjLeNbZbFpE1tKAmYhZGbxPmx`
- Entries close 7 December 2026 00:00 UTC; results due
  21 December 2026 08:00 UTC.
