---
name: incident-tagger
description: Tags a site's own near-miss, incident and safety observation reports (Excel/CSV exports from any EHS system, PDFs, Word files, emails, logbooks, in any language) using a fixed process-safety vocabulary and API RP 754 / IOGP 456 tiers. It then compares them with 1,376 real chemical accidents (EU eMARS + US CSB) and produces a cited report covering possible Tier 1/2 events to verify, a watchlist of reports that match deadly accident patterns with linked precedents, repeat reports on the same equipment, and the site's profile next to the accident data. Use this whenever someone wants to analyse, classify, trend or "make sense of" near misses, incident logs, safety observations, process safety events, PSE/LOPC data or lessons learned at a plant, refinery, chemical or industrial site, even if they don't mention tagging or the accident data.
---

# Incident tagger

Turns a pile of site reports into tagged, comparable data, then shows which small events follow the
same pattern as accidents that killed people elsewhere. The comparison data is 645 EU major accidents
(eMARS) and 122 US CSB investigations, tagged with the same lists. Up to 1,376 records are used to find precedents.

This output goes to people who make safety decisions, so the skill is built to be **conservative and
traceable**:
- every tag has a quote from the report, checked by script;
- every number carries its count and source, and shares under 5 cases are never shown as percentages;
- severity is never downgraded, and possible Tier 1/2 events are flagged for a person to verify, never confirmed;
- precedent facts come straight from the data file, never from memory.

Do not undo any of this to make the output look neater.

All commands below run from this skill's folder: `python scripts/psl.py <command>`. Standard library only.
`openpyxl`, `pypdf` and `python-docx` are needed only for .xlsx, .pdf and .docx input.

## Workflow

### 0. Check the data (a few seconds, every time)
```
python scripts/psl.py selfcheck
```
It must end with `all checks passed`. If not, stop and tell the user the bundled data is damaged.

### 1. Read the reports
```
python scripts/psl.py ingest <files or folders> --out <workdir>
```
Accepts .csv/.tsv (any delimiter or encoding), .xlsx (largest sheet, title rows skipped), .json/.jsonl,
.txt/.md (a logbook with many entries is split per entry), .pdf, .docx, .eml. Column names are recognised
in English, French, Spanish, Portuguese, German, Italian and Dutch. All non-empty columns are kept as
`Column: value` lines, so the tagger sees the site's own category and severity codes too.

Read the printed summary and `ingest_report.json`, then tell the user in two or three lines what was found:
- how many records came in;
- which columns were taken as id and date;
- any duplicates, very short reports, skipped files or scanned PDFs (these need OCR first).

If the columns were misread (e.g. the id column was missed), rerun with `--id-col "<name>"`, or
`--text-cols "A;B;C"` to restrict the text. Open 3-5 records in `records.jsonl` and check that the
text looks like real reports before tagging.

If the reports may contain personal names, mention that tagging runs locally and that names are
not needed. Do not copy personal data into summaries.

### 2. Tag
Read `references/site-tagging-guide.md` in full first. It holds the output format, the API RP 754 /
IOGP 456 tier rules, the conservative rules and worked examples. It points to
`references/accident-tagging-rules.md` for the scenario/phase/equipment definitions. Read the
sections it names there.

Start from the template either way. It writes one complete line per record and skips duplicates:
`python scripts/psl.py skeleton <workdir>/records.jsonl --out <workdir>/tags.jsonl`.

- **Up to ~40 records:** fill in `<workdir>/tags.jsonl` yourself. Writing it with a short Python script is fine.
- **More:** `python scripts/psl.py batches <workdir>/records.jsonl --size 25 --out <workdir>/batches`.
  Then start one sub-agent per batch (in parallel if you can), each told to: read
  `<skill>/references/site-tagging-guide.md` and the sections it cites, run `skeleton` on its batch
  file, fill in every record, and write `<workdir>/tags/batch_NNN.jsonl`. Give them absolute paths. Then
  `python scripts/psl.py merge <workdir>/tags --out <workdir>/tags.jsonl`.

### 3. Validate (repeat until clean)
```
python scripts/psl.py validate <workdir>/tags.jsonl --records <workdir>/records.jsonl
```
It checks every value against the vocabulary, every quote word-for-word against the report, that
every record was tagged, and the conservative rules (e.g. a loss of containment can't be Tier 4).
Fix each error by re-reading that report. Don't delete a tag to silence an error. Don't move on until it says `valid`.

### 4. Spot-check before reporting
Re-read every record tagged `Tier 1/2 candidate` or `Catastrophic`, plus 5 others chosen at random,
against their tags. Ask yourself whether a process-safety engineer would agree. Fix what is wrong and
validate again. Tell the user you did this and what you changed.

### 5. Build the report
```
python scripts/psl.py report <workdir>/tags.jsonl --records <workdir>/records.jsonl --out <workdir>/report --site "<site name>"
```
This writes `report.html`, `tagged-reports.csv` (ready to load back into their system) and `summary.json`.

Open `report.html` and check that it reads correctly. Then write `<workdir>/report/findings.md`: 3-6 bullets on what matters most, using **only** numbers and
IDs in `summary.json` / `report.html`. Each bullet names the report IDs or the count behind it. Lead
with anything to verify (Tier 1/2 candidates), then the top watchlist items, the "high potential, no matching
pattern" reports and repeat assets, then the profile. Write figures as "k of n" from the report. Use careful words: "matches a pattern
in which someone died in X of Y accidents", never "this will cause a fatality". Re-run `report` with
`--findings <workdir>/report/findings.md` so the bullets appear at the top.

### 6. Hand over
Give the user the paths to `report.html` and `tagged-reports.csv`, and repeat the findings in the chat. Close with
the limits in one or two lines:
- tags are AI-made from short texts and the watchlist needs review by a competent person;
- Tier 1/2 needs release quantities to confirm;
- the accident data shows patterns, not probabilities.

## What not to do
- Don't add accidents, statistics or regulations from memory. If a number isn't in the script output, it doesn't go in.
- Don't rank people or teams, or present the output as a judgement on individuals. Near-miss reporting only works when nobody is blamed for it.
- Don't claim a site is "safe" or "better than average". Near misses and accidents are different populations, so the comparison shows patterns, not performance.

## Files
- `scripts/psl.py`: all commands (`python scripts/psl.py -h`)
- `data/accidents.csv`, `data/vocab.json`: the accident data and the allowed tag values
- `references/site-tagging-guide.md`: how to tag site reports (read before tagging)
- `references/accident-tagging-rules.md`: the rules used for the accident data (definitions)
- `references/data-notes.md`: what the accident data is and its limits
