# Process Safety Lessons: barrier analysis of near misses

[![tests](https://github.com/luisantezana22/process-safety-lessons/actions/workflows/test.yml/badge.svg)](https://github.com/luisantezana22/process-safety-lessons/actions/workflows/test.yml)

**A Claude skill that reads a plant's near-miss reports the way a senior process safety engineer would. It asks
which barrier held, which failed, and whether the thing that saved you was a design or luck. Then it shows where
that same barrier failed before, using 1,376 real chemical accidents.**

## The problem
Every plant collects near-miss reports, often thousands of them. Each one is read once and closed. When they are
analysed at all, they are sorted into categories ("leak", "slip", "permit"), and the categories hide what matters.

A near miss is an accident where at least one barrier held. What a professional wants to know:
- **Which barriers failed or were missing?** Isolation on a single passing valve, a gas test in the wrong place, a high-level alarm nobody saw.
- **What stopped it, and was that by design or by chance?** A trip that worked is a good sign. A truck driver who happened to read a label is not a barrier you can count on twice.
- **Where else did that barrier fail, and what happened then?**

## What the skill does
You give it the reports in whatever form you have them:
- an export from any EHS system (CSV or Excel);
- PDFs or Word reports;
- emails;
- a shift logbook.

They can be in any language. For each report, Claude:
1. **Classifies it:** API RP 754 / IOGP 456 process safety tier, potential severity, accident pattern, job phase,
   equipment. Possible Tier 1/2 events are flagged for a person to verify, never confirmed.
2. **Analyses the barriers.** Each of 28 barrier types (prevention and mitigation, from isolation to emergency
   response) is marked as held, failed, missing or bypassed, and backed by a quote from the report. It also records
   what stopped the event, and whether that was **by design or by chance**.
3. **Lines each weak barrier up against the accident data.** Example: "Housekeeping failed (3 mm of sugar dust on
   the beams). This barrier also failed in 9 of 18 dust explosions", with links to the original reports, including
   Imperial Sugar (14 dead). Barriers the accident data has no tag for are marked as such, never shown as zero.
4. **Finds earlier warnings in waiting:** repeat reports on the same equipment.

The output is an HTML report (verify first → watchlist → barrier analysis → repeats → profile) and a CSV you can load
back into your system. See [`examples/input-output.html`](examples/input-output.html) for reports side by side with what the
skill wrote, and [`examples/demo.html`](examples/demo.html) for a full run.

## Does it work? A blind backtest on real warnings
The U.S. Chemical Safety Board found earlier warnings nobody acted on in 41 of its 122 investigations. We took the
full CSB reports and rewrote **108 of those warnings, from 39 accidents (75 deaths)**, as the near-miss reports
someone could have filed at the time. They were then tagged **blind**: the taggers never saw what happened next.

| | Observed | By chance |
|---|---|---|
| Warnings showing a barrier that **failed again** in the accident | **87 of 108** | 58.6 |
| Warnings pointing to the **same accident pattern** that followed | **71 of 108** | 12.3 |
| Accidents where at least one warning already showed a barrier that later failed | 37 of 39 | 33.3 |

The barriers that failed in the warning and again in the accident, most often:
- hazard identification;
- process control and operating limits;
- inspection;
- procedures;
- inherent design.

Method, every case, limits and the command to reproduce it are in [`validation/`](validation/). Read the limits: the
warnings are the ones the CSB chose to document, and no human expert panel has checked the tags yet.

## Built to be conservative
- **Every tag and every barrier has a quote,** checked word-for-word against the report by script. No quote, no tag.
- **Every number carries its count and source.** Shares based on fewer than 5 accidents are never shown as percentages.
- **Precedent facts come from the data file,** not from the AI.
- **Severity is never downgraded.** A loss of containment can't be classed below Tier 3.
- **A self-check runs first:** it reproduces the published figures of the underlying dataset before anything is produced.
- **It is not a risk assessment, a HAZOP or a prediction.** It shows which of your barriers look like the ones that
  failed elsewhere, so a competent person can decide what to do.

## The data
- 645 EU major accidents (eMARS, 1998-2025) and 122 U.S. CSB investigations, tagged with the same categories:
  scenario, phase, equipment, root cause, and detail on leaks, line openings, overfills and hot work.
- Failed barriers in the accidents are derived from those tags with a fixed mapping. The backtest found the derived
  barriers reliable but incomplete: 81 of 98 were confirmed against the full CSB reports, but they cover only 81 of
  226 report barriers. Treat accident barrier counts as minimums.
- Write-up of the dataset: [How chemical plants fail](https://personal-site-chi-sepia-61.vercel.app/explorers/eu-us-chemical-accidents.html).

## Install
**Claude Code**
```
/plugin marketplace add luisantezana22/process-safety-lessons
/plugin install process-safety-lessons@process-safety-lessons
```
Or copy `skills/incident-tagger` into `~/.claude/skills/`.

**Claude.ai / Claude Desktop:** zip `skills/incident-tagger` and upload it under Settings → Capabilities → Skills.

**Requirements:** Python 3.10+. The core needs no extra packages. For .xlsx, .pdf and .docx input:
`pip install openpyxl pypdf python-docx`.

## Use
Ask in plain words, for example:
> "Here's our near-miss export for 2024. Which ones should we worry about, and which barriers keep failing?"

Standards used:
- **API RP 754** (3rd ed.) and **IOGP Report 456** for process safety tiers;
- **CCPS** loss-of-containment definitions;
- barrier thinking as in bow-tie analysis.

The tagging rules are in [`core/site-tagging-guide.md`](core/site-tagging-guide.md).

## Run the tests
```
python tools/test.py
```
They cover:
- the data self-check;
- every input format;
- the validator refusing invented quotes, unknown barriers, a loss of containment below Tier 3, and `stopped_by` naming a barrier that didn't hold;
- the barrier report;
- reproduction of the published backtest.

They run on every push via GitHub Actions.

## Contributing
Welcome:
- new input formats;
- a human expert panel to check a sample of tags (the most valuable next step);
- an EU version of the backtest;
- corrections to dataset tags (please link the original report).

Edit files in `core/`, run `python tools/sync.py`, then `python tools/test.py`. **Never commit real site reports**,
even anonymised. `private/` and `site-data/` are git-ignored for local work.

## Repository layout
```
core/                     single source of truth: psl.py, accidents.csv, vocab.json, guides
skills/incident-tagger/   the skill (synced from core/)
validation/               CSB earlier-warnings backtest: inputs, method, results, scripts
examples/                 fictional inputs, outputs and demo.html
tools/sync.py, test.py    copy core/ into the skill; end-to-end checks
```

## Data, licence and credits
- Code: MIT (see `LICENSE`).
- Accident data: summaries, tags and lessons by Luis Antezana Tomasi, derived from **eMARS** (European Commission
  JRC, © European Union, reused with acknowledgement; changes: AI-written summaries and tags added) and the
  **U.S. Chemical Safety Board** (U.S. government work). The repository holds titles, links, derived tags and short
  verification quotes, not the original report texts. Not affiliated with the JRC or the CSB. See `DATA-NOTICE.md`.
- Your own reports stay on your machine, apart from the Claude session you run them in. The scripts make no network calls.

*Not engineering advice. Use alongside, never instead of, your permit-to-work system, hazard studies and competent people.*
