# Blind tagging for a backtest

You are tagging a batch of near-miss and incident reports from various US chemical sites, exactly as the
incident-tagger skill would tag a site's reports. Treat each report as if you received it on the day it was written.

**Blind rules (essential).** This is a test of whether the tool can spot danger in the report itself.
- Tag only from the text of each report.
- Do not open `data/accidents.csv`, and do not run `match`, `profile` or `report`.
- Do not search the web or any file for these sites or events.
- If you recognise a site or company, ignore anything you know about what happened there later. Judge potential
  severity, the tier and the barriers only from what this report says.

**What to do**
1. Read `SKILL/SKILL.md`, then `SKILL/references/site-tagging-guide.md` in full (section 3b on barriers matters most),
   plus the sections of `SKILL/references/accident-tagging-rules.md` that the guide points to.
2. Run `python SKILL/scripts/psl.py skeleton BATCH_FILE --out OUT_FILE` to get one template line per report.
3. Fill in every report following the guide: record type, tier, loss of containment, potential severity, phase,
   scenario, equipment, hazards, causes, detail tags, keywords, **barriers with quotes**, `stopped_by` and
   `stopped_by_design`, evidence, confidence and notes. Writing the file with a Python script is fine.
4. Run `python SKILL/scripts/psl.py validate OUT_FILE --records BATCH_FILE` and fix every error until it says `valid`.
5. Reply with three lines: the number tagged, the number of validate rounds, and any reports you found hard to tag and why.
