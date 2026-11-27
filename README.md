# Process Safety Lessons

[![tests](https://github.com/luisantezana22/process-safety-lessons/actions/workflows/test.yml/badge.svg)](https://github.com/luisantezana22/process-safety-lessons/actions/workflows/test.yml)

**Two Claude skills that bring 1,376 real chemical accidents to the point of work.**

Most of what went wrong in chemical plants has already been written down. It rarely reaches the next
shift, the next site or the next owner. These skills put the EU and US accident records to work on
**your own documents**:

| Skill | You give it | You get |
|---|---|---|
| **`incident-tagger`** | Your near-miss, incident and observation reports, in any format and any language | Every report tagged (with a quote as evidence), process safety tier per API RP 754 / IOGP 456, a **watchlist** of reports that match accident patterns where people died (with linked precedents), **repeat reports** on the same equipment, and your profile next to the accident data. Delivered as an HTML report and a CSV for your own system. |
| **`job-briefing`** | A work permit, JSA or one line ("replace the gasket on the chlorine line, contractor, night shift") | A one-page **pre-job briefing**: what went wrong when others did this job, 5-8 yes/no checks each citing a real accident, stop conditions, and a sign-off box. Printable A4. |

Built on an open dataset of **645 EU major accidents (eMARS, 1998-2025)** and **122 US Chemical Safety
Board investigations**, all tagged with the same categories (scenario, job phase, equipment, root cause, plus
detail on leaks, line openings, overfills and hot work). Full write-up:
[How chemical plants fail](https://personal-site-chi-sepia-61.vercel.app/explorers/eu-us-chemical-accidents.html).

## Built to be conservative

This is for safety work, so it is designed to under-claim:

- **Every tag has a quote.** A script checks each quote word-for-word against the report. No quote, no tag.
- **Every number has its count and source.** Shares based on fewer than 5 accidents are never shown as percentages.
- **Precedent facts come from the data file, not from the AI.** The briefing renderer fills in each case's title, year, deaths and link from the data, and refuses case IDs that don't exist or checks that cite nothing.
- **Severity is never downgraded.** A loss of containment can't be classed below Tier 3. Possible Tier 1/2 events are flagged for a person to verify against the API RP 754 thresholds, never confirmed.
- **A self-check runs first.** It reproduces the published figures (645 / 122 records, 41 of 122 CSB investigations with earlier warnings, and so on) before anything is produced.
- It is **not** a risk assessment, a HAZOP or a prediction. It shows what happened elsewhere so a competent person can decide what to do.

## Install

**Claude Code (recommended)**
```
/plugin marketplace add luisantezana22/process-safety-lessons
/plugin install process-safety-lessons@process-safety-lessons
```
Or copy `skills/incident-tagger` and `skills/job-briefing` into `~/.claude/skills/`.

**Claude.ai / Claude Desktop:** zip one skill folder (e.g. `skills/job-briefing`) and upload it under
Settings → Capabilities → Skills.

**Requirements:** Python 3.10+. The core needs no extra packages. For .xlsx, .pdf and .docx input:
`pip install openpyxl pypdf python-docx`.

## Use

Just ask Claude in plain words. For example:

> "Here's our near-miss export for 2024 (attached). What should we worry about?"

> "Make a toolbox talk for tomorrow: contractors replacing the gasket downstream of XV-210 on the liquid chlorine line."

### Supported report formats
CSV/TSV (any delimiter or encoding, title rows are skipped), Excel .xlsx, JSON/JSONL, PDF (text, not
scanned), Word .docx, emails .eml, and text logbooks with many entries. Column names are recognised in
English, French, Spanish, Portuguese, German, Italian and Dutch, so exports from most EHS systems
(Intelex, Enablon, Sphera, Cority, SAP EHS, in-house Excel) work without mapping. Reports can be in any
language. Tags are in English and quotes stay in the original language.

### Standards used
- **API RP 754** (3rd ed.) and **IOGP Report 456**: process safety event tiers 1-4.
- **CCPS** loss-of-primary-containment definitions.
- Accident categories follow the tagging rules published with the dataset (`core/source-tagging-rules.md`).

### See it in action
Open [`examples/demo.html`](examples/demo.html) (download the repo, then open the file in a browser). It walks through two real runs, from what the user types to the files they get.

### Try it on the examples
`examples/inputs/` holds fictional reports in four formats (EHS export, French Excel, shift logbook,
Word report). `examples/outputs/` has what the skills produced from them.

## How it was tested
Each skill was run end to end by independent agents that followed only the written instructions, in two rounds, with
fixes between rounds:
- **incident-tagger:** 18 fictional reports in 4 formats and 2 languages, including a duplicate, a 4-word
  report and a multi-entry logbook.
- **job-briefing:** a chlorine gasket change, welding on an in-service gasoline tank roof, a nitrogen-blanketed
  reactor entry, and an ammonia filter opening requested in Spanish.

Automated checks include:
- the self-check against the published figures;
- the validator (vocabulary, quotes found word-for-word in the report, API RP 754 consistency);
- the briefing renderer's refusal of made-up figures, case IDs and percentages.

## Known limits
- Some scenarios have few accidents (e.g. confined space: 9). The tools show counts, not percentages, below 5 cases,
  and the briefing says when the evidence is thin.
- Detail tags (leak point, isolation gap, overfill barrier, hot work) exist only for 233 European reports, about two
  thirds low confidence. US cases have none.
- Some chemicals have few close precedents. The briefing says so rather than stretching weak matches.
- Tier, severity and loss-of-containment calls on short near-miss texts are judgement calls. The guide gives
  tie-break rules, and every call is written in `notes` for review.

## Run the tests
```
python tools/test.py
```
33 checks: the data self-check, code copies in sync, every input format, and the safety guards (the validator and
briefing renderer must refuse invented figures, unknown case IDs, quotes not in the report, and a loss of
containment classed below Tier 3). They run on every push via GitHub Actions.

## Contributing
Issues and pull requests are welcome: new input formats, translations of the briefing labels, more checks
in `core/checks-library.md` (each one must be backed by accidents in the data), and corrections to tags in the
dataset (please link the original report). Edit files in `core/`, run `python tools/sync.py`, then `python tools/test.py`.
**Never commit real site reports**, even anonymised. The `private/` and `site-data/` folders are git-ignored for
local work.

## Repository layout
```
core/                 single source of truth: psl.py, accidents.csv, vocab.json, guides
skills/incident-tagger/   self-contained skill (synced from core/)
skills/job-briefing/      self-contained skill (synced from core/)
tools/sync.py         copies core/ into each skill after edits
tools/test.py         end-to-end checks (also run by CI)
examples/             fictional inputs and sample outputs
```
Command line, without Claude: `python skills/job-briefing/scripts/psl.py -h`.

## Data, licence and credits
- Code: MIT (see `LICENSE`).
- Accident data: summaries, tags and lessons by Luis Antezana Tomasi, derived from **eMARS** (Major
  Accident Reporting System, European Commission Joint Research Centre, https://emars.jrc.ec.europa.eu/,
  © European Union, reused with acknowledgement; changes: AI-written summaries and tags added) and the
  **U.S. Chemical Safety Board** (https://www.csb.gov, U.S. government work). The repository holds report
  titles, links and derived tags, not the original report texts. Not affiliated with the JRC or the CSB.
  See `DATA-NOTICE.md`.
- Your own reports never leave your machine except through the Claude session you run them in.
  The scripts make no network calls.

*Not engineering advice. Use alongside, never instead of, your permit-to-work system, hazard
studies and competent people.*
