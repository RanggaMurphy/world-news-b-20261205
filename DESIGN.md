# Design notes — the 5 December 2026 page

## The canvas

A single 1024-by-1024 sheet in a warm cream tone (`#FAF4E0`),
framed by a thin darker rim. Across the top runs a black ribbon
with the title in bold serif and the date in gold serif beneath
it. No photograph appears anywhere: each story gets a small
vector drawing built by the program, and each drawing carries
its own data — a figure, a tiny chart, or a callout label.

## Bands, top to bottom

| Band | Y | What sits there |
| --- | --- | --- |
| Masthead | 8-64 | Title plus date |
| Regions | 70-90 | Coloured chips with story counts |
| Markets | 94-130 | Two rows of four tickers |
| UTC | 136-154 | Six time stamps |
| Features | 160-352 | Stories 1-3 with drawn scenes |
| Numbers | 350-412 | Six large coloured figures |
| Grid | 418-592 | Stories 4-13, two rows of five |
| Map | 598-766 | Landmass map with pin legend |
| Briefs | 772-958 | Stories 14-37, two columns |
| Date check | 964-1016 | Red frame, exclusions named |

## Three tiers of stories

1. Stories 1-3 are the day's most visual and dramatic items:
   the jet down over the Strait of Hormuz, the Papua toll, and
   the Bitcoin plunge. Each one gets a wide drawn scene, a large
   headline, a summary of three to four lines and a certainty chip.
2. Stories 4-13 form a grid of ten smaller cards: a compact scene
   carrying its data, a headline of at most two lines, one summary
   line and a certainty chip.
3. Stories 14-37 are briefs, one line each across two columns: a
   red number, a small three-band flag chip, the country name in
   its own colour, then a short headline. The country name is never
   repeated at the start of the headline text.

## The world map

The map shows real continents as filled shapes, plotted from a
hand-built lon/lat landmass dataset that lives inside `render.py`
— North and South America, Africa with Madagascar, Eurasia,
Britain, Japan, Australia, New Zealand, Indonesia and Iceland —
projected equirectangularly onto the map box. Pins 1-13 are red
circles holding white numbers; where true positions bunch up
(the Levant, the US east coast) a pin is shifted slightly, with
a thin leader line running back to its true spot. The legend
stands to the right of the map in two columns, near the middle
of the section, with the note "Pins are numbered 1-13 in story
order" above it. A legend entry reads: red number, country in
its own colour, place in black. Country colours run one per
country and are shared with the briefs. The HOW SURE key runs
as a single line under the map.

## How sure we are

Each story carries one of four labels, and the key is printed
under the map: CONFIRMED (two or more outlets), OFFICIAL
(on the record), REPORTED (a single wire or local outlet),
CLAIM (one side's claim). The labels stay honest and varied:
6 CONFIRMED,
18 OFFICIAL, 12 REPORTED, 1 CLAIM.

## Reading at 300 px

Briefs are set at 13 pt and the whole page is checked at 300 px
wide: headlines, numbers and briefs must stay readable. Where a
line would overflow, it is cut short at a word boundary with an
ellipsis rather than shrinking the type. The audit in
`render.py --report` flags any feature or grid headline that
wraps past two lines.
