---
name: job-briefing
description: Writes a one-page pre-job safety briefing (toolbox talk) for a specific task at a chemical, refinery or process plant. You give it a work permit, work order, JSA/JHA or a plain description ("replace gasket on the chlorine line, contractor, night shift"). It classifies the job, pulls the closest real accidents from 1,376 EU eMARS and US CSB cases, and produces cited yes/no checks, stop conditions and "it happened before" precedents linked to the original reports, as a printable A4 page. Use this whenever someone prepares maintenance, hot work, line breaking, cleaning, tank entry, startup, loading or any non-routine job and wants a briefing, toolbox talk, safety moment, lessons from past accidents, "what could go wrong" or "has this happened before", even if they don't say "briefing".
---

# Job briefing

Turns a job description into a one-page briefing the crew reads before starting. It covers:
- what went wrong when others did this kind of job;
- what to check;
- when to stop.

The value is that every point comes from real accidents that are cited and linked, not from generic
advice. So the rules are:
- **Every check cites the data**: case IDs or a number from the profile, with its count. A check you
  can't cite goes under "Limits" as general good practice.
- **Precedent facts come from the data file.** You write only *why* each case is relevant. The
  renderer fills in title, year, deaths, summary and link from `data/accidents.csv`, and refuses IDs
  that aren't in it.
- **Conservative.** The briefing supports the permit-to-work, JSA and site procedures and never
  replaces them. Never tell someone a job is safe. If the job description is missing something that
  changes the hazard (which chemical, whether the line is live, who isolates), ask before writing, or
  name the gap in the briefing.

Commands run from this skill's folder: `python scripts/psl.py <command>`. Standard library only.

## Workflow

### 1. Check the data
`python scripts/psl.py selfcheck` must end with `all checks passed`.

### 2. Understand the job
From the user's text or file (read permits/JSAs as given), pin down:
- the task;
- the equipment;
- the material and its state;
- what isolation is planned;
- who does it (contractor or not);
- when (night shift, during a turnaround or not).

Ask at most 2-3 short questions, and only if the answers would change the scenario or the checks. Otherwise go
ahead and list the assumptions in the briefing's "Limits".

### 3. Classify with the accident vocabulary
Pick, using the exact strings from `python scripts/psl.py vocab`:
- `scenario`: the main way this job could go wrong. If the job has a second clear way (hot work on a
  tank that must be entered), run steps 4-5 for both and merge the results.
- `phase`, 1-3 `equipment` and `hazards`;
- `keywords`: chemical names in English, plus specific items like "filter", "gasket", "scaffold";
- detail values where they apply (e.g. `line_opening_isolation_gap=Single valve leaked or was opened` if the plan isolates with one valve).

Definitions are in `references/accident-tagging-rules.md` if a choice is unclear.

### 4. Get the numbers
```
python scripts/psl.py profile --scenario "<scenario>" [--phase "<phase>"]
```
Use the scenario-only profile for headline numbers. Add `--phase` or `--equipment` (one value) only if n stays ≥ 5.
Keep a list of every profile query you run: the renderer recomputes them to check your numbers.
Read `n`, `with_deaths` for Europe and USA, `earlier_warnings_not_acted_on`, `top_root_causes` and `detail_tags`.

### 5. Find precedents
```
python scripts/psl.py match --scenario "<s>" --phase "<p>" --equipment "<e1;e2>" --hazards "<h1;h2>" --keywords "<k1;k2>" [--detail key=value] --top 12
```
Then run a **chemical-only** query, `--keywords "<chemical>" --top 12` with no scenario, because accidents with the
same chemical are often tagged with another scenario. `--detail` adds points only to EU records, since CSB cases
have no detail tags. If US cases disappear, run once without it. Records with `in_comparison_set: false` are
older or minor eMARS events: they can be used, and the briefing marks them.

Read all the results (`what_happened`, `lesson`, `why_matched`). Choose the **3-5 that would mean the
most to this crew**: same chemical, same equipment, same mistake. A death counts for more than a
near miss. A CSB investigation counts for more than a one-line report. If the matches are weak (no
shared scenario), try different keywords or a broader query, and say so in Limits if they stay weak.

### 6. Write the checks
Open `references/checks-library.md` and take the section for your scenario plus the phase notes.
Keep 5-8 checks:
- reworded for this equipment and chemical ("Who has proven 4-PL-201 is drained, and how?");
- each one a question with a clear answer at the job site ("Who has proven...?", "Is...?");
- each one citing a precedent ID that shows that failure (`cases`), a profile number (`stat`), or both.

Write every figure as **"k of n"** (e.g. "15 of 44 EU line-opening accidents"), never as a percentage,
and only figures that appear in your profile outputs. The renderer recomputes them and refuses anything else.

Controls that matter but no accident in the data shows (fire watch, PPE grade, foam readiness) go in
`good_practice`. They are printed under a separate heading that says they are not from the data. Keep it to 3-4 items.

Add 2-4 stop conditions.

### 7. Write `brief.json` and render
```json
{
 "job_title": "Gasket replacement, chlorine line CL-104",
 "job": "Replace leaking gasket on flange at CL-104 discharge; contractor crew; night shift.",
 "site": "", "date": "", "prepared_by": "",
 "tags": {"scenario": "Opening equipment not isolated", "phase": "Maintenance / repair",
          "equipment": ["Piping", "Valve"], "hazards": ["Toxic or corrosive chemicals"], "keywords": ["chlorine", "gasket"]},
 "profiles": [{"scenario": "Opening equipment not isolated", "phase": null, "equipment": null}],
 "headline": "Opening a line that is not fully isolated is one of the deadliest jobs in the data: someone died in 21 of 44 such EU accidents and 9 of 12 US ones.",
 "stats": [{"text": "Someone died in 21 of 44 European and 9 of 12 US accidents where equipment was opened without full isolation.",
            "source": "psl.py profile --scenario 'Opening equipment not isolated' (EU eMARS + US CSB comparison set)"}],
 "checks": [{"check": "Who has proven CL-104 is isolated, drained and depressurised, and how?",
             "why": "In several precedents the line was assumed empty.", "cases": ["E001234", "C3561"]},
            {"check": "...", "why": "...", "stat": "15 of 44 EU line-opening accidents: single valve leaked or was opened"}],
 "good_practice": ["Escape route upwind agreed and kept clear"],
 "stop_conditions": ["Pressure gauge does not read zero after venting", "..."],
 "precedents": [{"id": "E001234", "why_relevant": "Same job: gasket change on a toxic line isolated by one valve."}],
 "limits": "Assumed the line is in chlorine service and isolated by a single valve; adjust if not. ..."
}
```
`headline` is one sentence with a "k of n" figure from the profile. `stats` hold 1-3 figures, each with its source.
`profiles` lists every profile query whose numbers you used.
Then:
```
python scripts/psl.py briefing <workdir>/brief.json --out <workdir>/briefing
```
The renderer refuses to build if a check cites nothing, a case ID is not in the data, or a "k of n" figure is
not in the listed profiles. Read the errors, fix the JSON and rerun. Don't drop a check just to get past an error.
It writes (into the `--out` folder) `briefing.md` (for chat, email or the permit pack) and `briefing.html` (A4, print to PDF, with sign-off lines).

### 8. Hand over
Show the briefing (the markdown is fine in chat) and give both file paths. Point out any assumptions
the user should confirm.

**Language:** write the content (title, job, headline, stats, checks, stop conditions, relevance, limits) in the
user's language. Set `"language"` to `en`, `es`, `fr`, `pt` or `de` so the headings match. Figures can be written
"k de n", "k sur n" and so on: the renderer checks those too. Case titles and summaries stay in English, as in
the data, and the renderer says so.

**Numbers:** a percentage is accepted in `why` or `why_relevant` only when it is quoted from a cited case's summary
(e.g. "oxygen at 8-10%"). Any other data figure is written as "k of n".

## What not to do
- Don't write facts about an accident that aren't in the `match`/`profile` output, and don't add statistics, regulations or standards clauses from memory.
- Don't call a job "low risk" or "safe". The briefing describes what went wrong elsewhere. The permit system decides.
- Don't pad with generic PPE advice. Every line should be something an accident in the data shows matters.

## Files
- `scripts/psl.py`: `selfcheck`, `vocab`, `profile`, `match`, `briefing`
- `data/accidents.csv`, `data/vocab.json`: accident data and allowed tag values
- `references/checks-library.md`: checks and stop conditions by scenario and phase
- `references/accident-tagging-rules.md`: definitions of scenario, phase, equipment and so on
- `references/data-notes.md`: what the data is and its limits
