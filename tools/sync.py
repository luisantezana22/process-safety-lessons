"""Copy the shared files in core/ into each skill so every skill folder works on its own
(Claude Code plugin, ~/.claude/skills, or a zip uploaded to claude.ai). Run after editing core/."""
import os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(ROOT, "core")
PLAN = {
    "incident-tagger": {
        "scripts": ["psl.py"], "data": ["accidents.csv", "vocab.json"],
        "references": [("site-tagging-guide.md", "site-tagging-guide.md"),
                       ("source-tagging-rules.md", "accident-tagging-rules.md"), ("data-notes.md", "data-notes.md")],
    },
    "job-briefing": {
        "scripts": ["psl.py"], "data": ["accidents.csv", "vocab.json"],
        "references": [("checks-library.md", "checks-library.md"),
                       ("source-tagging-rules.md", "accident-tagging-rules.md"), ("data-notes.md", "data-notes.md")],
    },
}
for skill, parts in PLAN.items():
    for sub, files in parts.items():
        d = os.path.join(ROOT, "skills", skill, sub)
        os.makedirs(d, exist_ok=True)
        for f in files:
            src, dst = (f, f) if isinstance(f, str) else f
            shutil.copyfile(os.path.join(CORE, src), os.path.join(d, dst))
            print(f"{skill}/{sub}/{dst}")
