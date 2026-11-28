---
name: incident-tagger
description: Barrier analysis of a site's own near-miss, incident and safety observation reports (Excel/CSV exports from any EHS system, PDFs, Word files, emails or logbooks, in any language), checked against 1,376 real chemical accidents (EU eMARS + US CSB). For each report it records which safety barriers held, failed, were missing or were bypassed, and whether the event was stopped by design or by chance. It lines each failed barrier up against accidents where the same barrier failed, classifies process safety events per API RP 754 / IOGP 456, finds repeat reports on the same equipment, and produces a cited HTML report and CSV. Use this whenever someone wants to analyse, classify, trend, review or "make sense of" near misses, incident logs, safety observations, process safety events, LOPC data or lessons learned at a plant, refinery, chemical or industrial site, even if they don't mention barriers, tagging or the accident data.
---

# Incident tagger: barrier analysis of near misses

A near miss is an accident where at least one barrier held. This skill reads a site's reports and answers the
questions a senior process safety engineer would ask:
- Which barriers failed, and which one held?
- Was the one that held a designed barrier, or luck?
- Where else did that same barrier fail, and who died?

It compares the site's reports with 645 EU major accidents (eMARS) and 122 US CSB investigations, all tagged with
the same categories, and uses all 1,376 records as precedents.

**Why it is built to be strict.** The output goes to people who make safety decisions:
- every tag and every barrier is backed by a quote, and the quotes are checked by script;
- every number carries its count and source, and shares below 5 cases are never shown as percentages;
- severity is never downgraded, and possible Tier 1/2 events are flagged for a person to verify, never confirmed;
- precedent facts come from the data file, never from memory.

Keep all of this, even when it makes the output less tidy.

**Evidence that it works.** The repository's `validation/` folder holds a blind backtest. The earlier warnings the CSB
documented before its investigated accidents were tagged by this skill's rules without knowledge of the accident, then
compared with what failed in the accident.

Commands run from this skill's folder: `python scripts/psl.py <command>`. Standard library only.
`openpyxl`, `pypdf` and `python-docx` are needed only for .xlsx, .pdf and .docx input.

## Workflow

### 0. Check the data
`python scripts/psl.py selfcheck` must end with `all checks passed`. If it doesn't, stop and say the bundled data is damaged.

### 1. Read the reports
```
python scripts/psl.py ingest <files or folders> --out <workdir>
```
It accepts:
- .csv/.tsv (any delimiter or encoding);
- .xlsx (largest sheet, title rows skipped);
- .json/.jsonl;
- .txt/.md (a logbook is split into one record per entry, and each entry keeps the logbook header);
- .pdf, .docx, .eml.

Column names are recognised in seven languages, and dates are converted to YYYY-MM-DD.

Tell the user, in two or three lines:
- how many records came in;
- which columns were taken as id and date;
- any duplicates, very short reports, skipped files or scanned PDFs (these need OCR first).

If columns were misread, rerun with `--id-col` or `--text-cols`. Look at 3-5 records in `records.jsonl` before tagging.
Tagging runs locally and personal names are not needed. Don't copy names into summaries.

### 2. Tag, including barriers
Read `references/site-tagging-guide.md` in full first, especially **section 3b (barriers)**: it is the heart of the
analysis. The guide points to `references/accident-tagging-rules.md` for the scenario, phase and equipment definitions.

Start from the template, which writes one complete line per record and skips duplicates:
`python scripts/psl.py skeleton <workdir>/records.jsonl --out <workdir>/tags.jsonl`.

- **Up to ~40 records:** fill it in yourself. A short Python script that writes the JSON is fine.
- **More than that:**
  1. Run `python scripts/psl.py batches <workdir>/records.jsonl --size 25 --out <workdir>/batches`.
  2. Start one sub-agent per batch, in parallel if you can. Tell each one to read the guide, run `skeleton` on its
     batch, fill in every record, and write `<workdir>/tags/batch_NNN.jsonl`. Give it absolute paths.
  3. Run `python scripts/psl.py merge <workdir>/tags --out <workdir>/tags.jsonl`.

### 3. Validate, repeating until it is clean
```
python scripts/psl.py validate <workdir>/tags.jsonl --records <workdir>/records.jsonl
```
It checks:
- every value against the vocabulary, including the 28 barrier types;
- every quote, barrier quotes included, word-for-word against the report;
- that every record was tagged;
- the safety rules: a loss of containment can't be Tier 4, `stopped_by` must be a barrier that held, and so on.

Fix each error by re-reading the report. Don't delete a tag to silence an error.

### 4. Spot-check
Re-read every record tagged `Tier 1/2 candidate`, `Catastrophic` or stopped by chance, plus 5 others at random,
against the original text. Ask yourself whether a process safety engineer would agree with the barrier calls.
Fix what is wrong, validate again, and tell the user what you changed.

### 5. Build the report
```
python scripts/psl.py report <workdir>/tags.jsonl --records <workdir>/records.jsonl --out <workdir>/report --site "<site name>"
```
This writes `report.html`, `tagged-reports.csv` (ready to load back into their system) and `summary.json`. The report sections are:
1. **Verify first:** possible Tier 1/2 events.
2. **Watchlist:** reports matching deadly accident patterns. Each shows which barrier stopped it, which barriers did not
   hold, how often each of those failed in accidents of the same pattern, and linked precedents.
3. **Barrier analysis:** reports stopped by chance, and a barrier-by-barrier table of the site against the accidents.
4. **Earlier warnings in waiting:** repeat reports on the same equipment.
5. **Profile:** the site next to the accident data.
6. **Classification summary.**
7. **Data quality.**

Open `report.html` and check that it reads correctly. Then write `<workdir>/report/findings.md`: 3-6 bullets using **only**
numbers and IDs from `summary.json` or the report, with each bullet naming the report IDs or the count behind it. Order:
1. what to verify (Tier 1/2);
2. events stopped by chance;
3. the top watchlist items, each with the barrier that did not hold and where it failed before;
4. repeat assets;
5. the profile.

Write figures as "k of n". Use careful words: "this barrier also failed in 9 of 56 such accidents", never "this will
cause a fatality". Re-run `report` with `--findings <workdir>/report/findings.md` so the bullets appear at the top.

### 6. Hand over
Give the user the paths to `report.html` and `tagged-reports.csv`, and repeat the findings in the chat. Close with the limits in one or two lines:
- the tags are AI-made from short texts, so a competent person reviews the watchlist;
- Tier 1/2 needs release quantities to confirm;
- the accident data shows patterns, not probabilities;
- barrier counts for the accidents are derived from their tags, so they are minimums.

## What not to do
- Don't add accidents, statistics or regulations from memory. A number that isn't in the script output doesn't go in.
- Don't rank people or teams, or present the output as a judgement on individuals. Near-miss reporting only works when nobody is blamed for it.
- Don't claim a site is "safe" or "better than average". Near misses and accidents are different populations: the comparison shows patterns, not performance.
- Don't present a barrier as "the cause". Barriers are layers, and an accident needs several to fail.

## Files
- `scripts/psl.py`: all commands (`python scripts/psl.py -h`)
- `data/accidents.csv`, `data/vocab.json`: the accident data, and the allowed tags and barrier types
- `references/site-tagging-guide.md`: how to tag site reports, including barriers (read before tagging)
- `references/accident-tagging-rules.md`: the rules used to tag the accident data
- `references/data-notes.md`: what the accident data is, its limits, and how barriers are derived for accidents
