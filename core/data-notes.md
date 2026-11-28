# About the bundled accident data

`data/accidents.csv` has 1,376 records, one per accident or event:

| Source | Records | In comparison set | What it is |
|---|---|---|---|
| eMARS (EU Major Accident Reporting System, JRC) | 1,254 | 645 major accidents, 1998-2025 | Reports made by EU member-state authorities under the Seveso Directive |
| U.S. Chemical Safety Board | 122 | 122 | Completed CSB investigations since 1998 |

The **comparison set** (`in_comparison_set = True`) is the like-for-like set used for all shares and
"accidents with a death" figures. The other 609 eMARS records (older accidents, near misses, other
events) are used only to find precedents.

## Columns you will use
`id` (E... = eMARS, C... = CSB), `region`, `source`, `year`, `title`, `sector`, `scenario`, `phase`,
`equipment`, `events`, `hazards`, `root_causes`, `deaths`, `reached_beyond_site`,
`earlier_warnings_not_acted_on`, `fixes_named`, `what_happened`, `lesson`, `tag_confidence`,
`source_url` (link to the original report), detail tags (`leak_*`, `line_opening_*`, `overfill_*`, `hot_work_*`).
Multi-value cells are separated by `; `.

## How it was built
AI read every report and tagged it against fixed lists. A sample was checked by hand, and all European
tags were checked against the authorities' own codes. 233 European reports were re-read for detail
on leaks, line openings, overfills and hot work; each detail tag is backed by a quote. The full rules are
in `accident-tagging-rules.md`.

## Limits to state when you use it
- European reports are shorter and name fewer causes (2.2 vs 4.0 per accident). European cause shares are minimums.
- About two thirds of the detail tags are low confidence, because many eMARS reports are short.
- The CSB chooses which accidents to investigate, so US shares describe investigated accidents, not all US accidents.
- "Share of accidents with a death" describes what happened in these accidents, not a probability at any site.
- Run `python scripts/psl.py selfcheck` to confirm the file is intact (it reproduces the published figures).

Data: eMARS (© European Union, reuse with acknowledgement) and the U.S. Chemical Safety Board (U.S.
government work). Compiled and tagged by Luis Antezana Tomasi. Not affiliated with either source.

## Barriers in the accident data
The accident records carry no barrier tags of their own. The skill derives the barriers that failed in each accident
from its root-cause and detail tags, using a fixed mapping in `psl.py` (`ROOT_CAUSE_TO_BARRIER`, `DETAIL_TO_BARRIER`).
For example, `Isolation / line opening / lockout` maps to `Isolation and energy control`, and the overfill detail
`No independent automatic shutdown` maps to `Safety instrumented function / interlock / trip`.

Only tags that name one barrier are mapped. `Missing or failed safeguards`, `Safety management / culture` and
`Gap in regulation or standards` are left out, and 145 of the 767 accidents end up with no derived barrier. The
derived counts are therefore **minimums**. The backtest in `validation/` measures how well they agree with barriers
read from the full CSB reports.
