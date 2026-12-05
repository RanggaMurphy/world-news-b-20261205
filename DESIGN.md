# Design — Saturday 5 December 2026

## Canvas

One page, 1024 by 1024, cream paper (`#FAF4E0`) with a thin
darker edge. A black masthead ribbon carries the title in bold
serif and the edition date in gold serif. Nothing on the page is
a photograph: every scene is a small vector drawing made by the
program, and every scene carries data — a number, a mini chart
or a callout.

## Vertical rhythm

| Band | Y | Contents |
| --- | --- | --- |
| Masthead | 8-64 | Title + date |
| Regions | 70-90 | Coloured chips + story counts |
| Markets | 94-130 | Two rows of four tickers |
| UTC | 136-154 | Six time stamps |
| Features | 160-352 | Stories 1-3, drawn scenes |
| Numbers | 350-412 | Six big coloured figures |
| Grid | 418-592 | Stories 4-13, two rows of five |
| Map | 598-766 | Landmass map + pin legend |
| Briefs | 772-958 | Stories 14-37, two columns |
| Date check | 964-1016 | Red frame, exclusions named |

## The three tiers

1. Features 1-3 are the most visual and dramatic stories of the
   day: the jet down over the Strait of Hormuz, the Papua toll,
   and the Bitcoin plunge. Each gets a wide drawn scene, a big
   headline, a three-to-four-line summary and a certainty chip.
2. The grid 4-13 is ten smaller cards: a compact scene with its
   data, a headline of at most two lines, one summary line and a
   certainty chip.
3. Briefs 14-37 are one line each in two columns: a red number,
   a small three-band flag chip, the country name in its own
   colour, then a short headline. The country name is never
   repeated at the start of the headline text.

## The map

The map is a real world map. Continents are filled silhouettes
plotted from a hand-built lon/lat landmass dataset embedded in
`render.py` — North and South America, Africa with Madagascar,
Eurasia, Britain, Japan, Australia, New Zealand, Indonesia and
Iceland — projected equirectangularly onto the map box. Pins
1-13 are red circles with white numbers; where true positions
crowd together (the Levant, the US east coast) a pin is nudged
with a thin leader line back to its true spot. The legend sits
to the right of the map in two columns, near the middle of the
section, with the note "Pins are numbered 1-13 in story order"
above it. Legend entries read: red number, country in its own
colour, place in black. Country colours are one per country and
are shared with the briefs. The HOW SURE key runs as one line
under the map.

## Certainty

Every story carries one of four labels, with the key printed
under the map: CONFIRMED (two or more outlets), OFFICIAL
(on record), REPORTED (one wire or local outlet), CLAIM (one
side's claim). The labels are honest and varied: 6 CONFIRMED,
18 OFFICIAL, 12 REPORTED, 1 CLAIM.

## Legibility

Briefs are set at 13 pt and the page is checked at 300 px wide:
headlines, numbers and briefs stay readable. Where a line would
overflow, it is shortened at a word boundary with an ellipsis
rather than shrinking the type. The audit in `render.py --report`
flags any feature or grid headline wrapping past two lines.
