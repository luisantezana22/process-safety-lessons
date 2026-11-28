# Validation: would it have flagged the warnings?

The U.S. Chemical Safety Board found **earlier warnings that nobody acted on** in 41 of its 122 investigations: leaks,
fires, near misses, failed tests and audit findings at the same site or company, before the accident. This folder
tests the incident-tagger against those warnings. Each warning is treated as a near-miss report and tagged blind,
then compared with what actually failed in the accident that followed.

## Results

| Test | Observed | By chance | p (one-sided) |
|---|---|---|---|
| Warnings that show a barrier that failed again in the accident | **87 of 108** | 58.6 | < 0.001 |
| Accidents where at least one warning showed a barrier that later failed | **37 of 39** | 33.3 | 0.037 |
| Warnings tagged with the same accident pattern as the accident that followed | **71 of 108** | 12.3 | < 0.001 |
| Warnings the skill would have put on its watchlist | 100 of 108 | n/a | n/a |

Barriers that failed in the warning and failed again in the accident, most often:
- hazard identification and risk assessment: 24 warnings;
- process control and operating limits: 15;
- inspection and testing (mechanical integrity): 15;
- operating procedure / checklist: 15;
- inherent safety / design: 12;
- safety instrumented functions and interlocks: 8;
- pressure relief: 8.

Full per-case table: `csb-warnings/results/backtest.html` (also as `.csv` and `.json`).

## How to read it
- **Same barrier, per warning (87 vs 58.6).** This is the main result. A barrier that was weak in the warning failed
  again in the accident about 1.5 times as often as chance would give. Chance is high because a few barriers
  (hazard identification, procedures, inspection) fail in most accidents.
- **Per accident (37 of 39 vs 33.3).** Almost every accident had a warning that already showed a weak barrier, but
  chance alone would get close. Read this as "the warnings were relevant", not as strong evidence.
- **Same pattern (71 vs 12.3).** The warnings mostly looked like the accident that followed. That fits the idea that
  accidents repeat their warnings. It is also partly built into the test, because the CSB documents the warnings it
  sees as related.
- **Watchlist (100 of 108).** This shows sensitivity only. These warnings were serious events, and with no log of
  ordinary near misses there is no way to measure how many false alarms the watchlist rule raises. Don't quote it as accuracy.
- **Derived accident barriers.** For all 767 accidents, the skill derives failed barriers from root-cause tags.
  Against barriers read from the full CSB reports, 81 of 98 derived barriers were confirmed (precision), but they
  cover only 81 of 226 report barriers (recall). The derived counts in the skill's reports are reliable minimums.

## Method
1. **Raw source.** The full CSB final report for each of the 41 investigations was downloaded from csb.gov
   (`tools/fetch_csb.py`, `tools/fetch_fix.py`) and its text extracted (`tools/extract_csb.py`). TPC Port Neches
   (C3607) was excluded because its PDF text cannot be extracted. Midland Resource Recovery (C3593) documented no
   earlier event at the same company (`method/no-warnings-found.txt`). That leaves **39 accidents, 75 deaths**.
2. **Warnings.** For each accident, up to three earlier warnings were rewritten as the near-miss report someone
   could have filed at the time:
   - no hindsight;
   - each one backed by a verbatim quote from the CSB report;
   - instructions in `method/1-extract-instructions.md`.

   A script checked every quote against the report text, and a hindsight word scan flagged 9 texts. All 9 were read
   by hand and kept, because the words referred to the earlier event itself (`method/hindsight-review.txt`).
   Result: **108 warnings**.
3. **Accident barriers.** Separately, the barriers the CSB says failed in each accident were tagged with the same
   28 barrier types, each with a verbatim CSB quote (`inputs/accident-barriers.jsonl`).
4. **Blind tagging.** The warnings were shuffled, given neutral IDs (R001-R108) and tagged by four separate agents
   following the skill exactly (`method/2-blind-tagging-instructions.md`). The agents never saw the accident, the
   accident data or the key. Every tag passed the skill's validator.
5. **Scoring** (`psl.py backtest`):
   - each accident is excluded from the statistics used to judge its own warnings;
   - `Follow-up of earlier warnings` is left out of the barrier comparison, because every accident here had
     earlier warnings by selection;
   - chance is measured by re-pairing warnings with random other accidents, 10,000 times.

## Limits
- These are the warnings the CSB chose to document after the fact: the clearest precursors, not a random sample of near misses.
- The warning texts, accident barriers and blind tags were all made by AI agents, the extraction agents knowing the
  accident and the taggers not. The taggers may still recognise famous sites from general knowledge. They were told
  to ignore it, but this can't be fully ruled out.
- No independent human expert has checked the tags yet. That is the next validation step: a blind panel of process
  safety engineers on a sample, with agreement measured using Cohen's kappa.
- US investigations only. The EU eMARS reports are too short to rebuild warnings from, so an EU version would be weaker.
- Small numbers: read the counts, not percentages.

## Reproduce
```
python skills/incident-tagger/scripts/psl.py backtest \
  --records validation/csb-warnings/inputs/warnings.jsonl \
  --tags validation/csb-warnings/inputs/blind-tags.jsonl \
  --key validation/csb-warnings/inputs/key.jsonl \
  --final validation/csb-warnings/inputs/accident-barriers.jsonl \
  --out validation/csb-warnings/results
```
`tools/test.py` re-runs this and checks the headline numbers.

CSB reports are U.S. government works. Quotes are short excerpts for verification, and each case links to its report on csb.gov.
