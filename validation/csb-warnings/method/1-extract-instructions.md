# Extracting earlier warnings and accident barriers from CSB reports

You are building the test set for a blind backtest of a near-miss analysis tool. For each assigned CSB investigation
you have the full text of the CSB report:
- `CSB_DIR/<ID>.txt`: the full report text;
- `CSB_DIR/<ID>.windows.txt`: passages containing words like "previous", "prior", "near miss" and "in 2009,". Start
  there, but search the full text too.

Work only from these files. Don't use memory, the web or the accident dataset.

## Task A: earlier warnings
Find the **earlier warning events** the CSB describes: incidents, near misses, leaks, fires, releases, alarms, failed
tests, audit or inspection findings, or known defects at the same site or company, **before** the accident, that were
not acted on or not acted on well enough. Take up to 3 per investigation: the clearest and most specific, each a
separate event or condition. Skip generic industry history and events at other companies.

Write each as **the near-miss or incident report someone at the site could have filed at the time**:
- 40-130 words, plain and factual, as an operator, engineer or inspector would write it;
- only facts the CSB report gives about that earlier event: equipment, material, what happened, what was done;
- **no hindsight**: no mention of the later accident, its date, deaths, explosion or consequences, nothing like
  "this later led to", and no CSB conclusions such as "the company failed to...". It must read as if written that day;
- if the CSB gives a date, keep it in the text. If the event was a recurring condition ("leaks occurred about monthly"),
  write it as one report of that condition.

One JSON object per line in `OUT_DIR/warnings_BATCH.jsonl`:
```json
{"id": "W-C3603-1", "accident_id": "C3603", "date": "2017-08 (as given, or empty)",
 "text": "<the near-miss report, written as at the time>",
 "csb_quote": "<verbatim sentence(s) from the CSB report supporting this warning, max 50 words>"}
```
If an investigation describes no concrete earlier event (only "warnings were missed" in general), write no warning
line for it, and add the ID to `OUT_DIR/none_BATCH.txt` with one line saying why.

## Task B: barriers that failed in the accident itself
Using the barrier types in section 3b of `GUIDE` (read that section: 28 types plus the chance barrier), list the
barriers the CSB identifies as **failed, missing or bypassed in the accident itself**, not in the warnings. Take 2-7,
the ones the CSB clearly states. Don't use the chance barrier here.

One JSON object per line in `OUT_DIR/final_BATCH.jsonl`:
```json
{"accident_id": "C3603", "barriers_failed": [{"barrier": "<exact barrier type>", "evidence": "<verbatim quote from the CSB report, max 40 words>"}]}
```

## Rules
- **Quotes are verbatim.** Copy them exactly from the .txt, including odd spacing from the PDF extraction where it is
  inside the quote. A script will check every quote against the text. Prefer quotes from a single line or sentence.
- Barrier names must match the list in section 3b exactly.
- Do Task B for every assigned ID, even if Task A found nothing.
- When finished, reply with a 3-line summary: warnings written, IDs with none, and anything odd.
