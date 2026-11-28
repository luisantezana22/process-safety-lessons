# Examples

Everything in `inputs/` is **fictional**: invented reports for a made-up "Site North", written to test the
skill on different formats (an EHS export with title rows and a duplicate, a French Excel sheet, a shift logbook,
a Word incident report). The plant, tags and events are not real.

`outputs/incident-tagger/` holds what the skill produced from them: the tags (including barriers), `report.html`
and `tagged-reports.csv`. The precedents cited are real accidents from the bundled EU eMARS and US CSB data,
linked to their original reports.

`demo.html` walks through the run from the user's message to Claude's answer, and shows the CSB backtest.

`input-output.html` puts four reports side by side with what the skill wrote (rebuilt from the real files by `tools/make_input_output.py`).
