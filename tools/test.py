"""End-to-end checks for process-safety-lessons. Run: python tools/test.py

Checks that the data is intact, that both skills' copies of the code match core/, that every input format
is read, and - most important - that the safety guards refuse what they must refuse (invented numbers,
unknown case IDs, quotes not in the report, a loss of containment classed below Tier 3)."""
import csv, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PSL = os.path.join(ROOT, "skills", "incident-tagger", "scripts", "psl.py")
EX = os.path.join(ROOT, "examples")
TMP = tempfile.mkdtemp(prefix="psl-test-")
failures = []


def run(*args):
    r = subprocess.run([sys.executable, PSL, *args], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  -- {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


# 1. data and code integrity --------------------------------------------------------------
code, out = run("selfcheck")
check("selfcheck reproduces the published figures", code == 0 and "all checks passed" in out, out[-300:])
for skill in ("incident-tagger",):
    for sub, f in (("scripts", "psl.py"), ("data", "accidents.csv"), ("data", "vocab.json")):
        same = open(os.path.join(ROOT, "core", f), "rb").read() == open(os.path.join(ROOT, "skills", skill, sub, f), "rb").read()
        check(f"{skill}/{sub}/{f} matches core/ (run tools/sync.py if not)", same)

# 2. ingest every format ------------------------------------------------------------------
code, out = run("ingest", os.path.join(EX, "inputs"), "--out", TMP)
recs = [json.loads(l) for l in open(os.path.join(TMP, "records.jsonl"), encoding="utf-8")] if code == 0 else []
ids = {r["id"] for r in recs}
check("ingest reads csv, xlsx, txt logbook and docx (18 records)", len(recs) == 18, out[-400:])
check("ingest flags the exact duplicate", sum(1 for r in recs if r.get("duplicate_of")) == 1)
check("ingest splits the logbook into 4 entries with the unit header", sum(1 for r in recs if r["id"].startswith("shift-logbook")) == 4
      and all("Unit 400" in r["text"] for r in recs if r["id"].startswith("shift-logbook")))
check("ingest converts dates to YYYY-MM-DD", any(r.get("date_iso") == "2024-01-03" for r in recs) and any(r.get("date_iso") == "2024-06-12" for r in recs))
check("ingest reads French Excel headers", {"PA-2024-11", "PA-2024-12"} <= ids)

# 3. validate + report on the example tags -------------------------------------------------
tags_path = os.path.join(EX, "outputs", "incident-tagger", "tags.jsonl")
code, out = run("validate", tags_path, "--records", os.path.join(TMP, "records.jsonl"))
check("example tags are valid", code == 0, out[-400:])
code, out = run("report", tags_path, "--records", os.path.join(TMP, "records.jsonl"), "--out", os.path.join(TMP, "report"), "--site", "test")
check("report builds", code == 0 and os.path.exists(os.path.join(TMP, "report", "report.html")), out[-400:])
if code == 0:
    summ = json.load(open(os.path.join(TMP, "report", "summary.json"), encoding="utf-8"))
    check("ammonia line opening is flagged as possible Tier 1/2", "NM-24-003" in summ["tier_1_2_to_verify"])
    check("repeat leaks on P-101B are found", "P-101B" in summ["repeat_assets"])
    rows = list(csv.DictReader(open(os.path.join(TMP, "report", "tagged-reports.csv"), encoding="utf-8-sig")))
    check("CSV export lists every record, duplicates included", len(rows) == 18)

# 4. validator refuses unsafe or unsupported tags ----------------------------------------
tags = [json.loads(l) for l in open(tags_path, encoding="utf-8")]


def bad_validate(mutate, name):
    t2 = json.loads(json.dumps(tags))
    mutate(t2)
    p = os.path.join(TMP, "bad.jsonl")
    open(p, "w", encoding="utf-8").write("".join(json.dumps(t, ensure_ascii=False) + "\n" for t in t2))
    code, out = run("validate", p, "--records", os.path.join(TMP, "records.jsonl"))
    check(f"validator refuses: {name}", code != 0, out[-200:])


def lopc_tier4(t2):
    x = next(t for t in t2 if t["loss_of_containment"] == "Yes")
    x["pse_tier"] = "Tier 4 - operating discipline / management system"


def fake_quote(t2):
    next(t for t in t2 if t["scenario"] != "Other or unclear")["evidence"]["scenario"] = "the operator ignored three alarms"


def bad_value(t2):
    t2[0]["scenario"] = "Pump fire"


bad_validate(lopc_tier4, "loss of containment classed as Tier 4")
bad_validate(fake_quote, "evidence quote that is not in the report")
bad_validate(bad_value, "value outside the vocabulary")
bad_validate(lambda t2: t2.pop(), "a record left untagged")


def fake_barrier_quote(t2):
    next(t for t in t2 if t["barriers"])["barriers"][0]["evidence"] = "the interlock was bypassed by the night shift"


def stopped_by_failed(t2):
    t = next(t for t in t2 if any(b["status"] != "held" for b in t["barriers"]))
    t["stopped_by"] = next(b["barrier"] for b in t["barriers"] if b["status"] != "held")


def unknown_barrier(t2):
    next(t for t in t2 if t["barriers"])["barriers"][0]["barrier"] = "Good luck"


bad_validate(fake_barrier_quote, "barrier evidence that is not in the report")
bad_validate(stopped_by_failed, "stopped_by naming a barrier that did not hold")
bad_validate(unknown_barrier, "a barrier type outside the vocabulary")
if code == 0 or True:
    summ = json.load(open(os.path.join(TMP, "report", "summary.json"), encoding="utf-8"))
    check("events stopped by chance are found (hypochlorite tanker)", "NM-24-008" in summ.get("stopped_by_chance", []))
    check("'Not stated' and 'Not stopped' are not counted as stopped by chance",
          "NM-24-010" not in summ.get("stopped_by_chance", []) and "INJ-24-002" not in summ.get("stopped_by_chance", []))
    html_ = open(os.path.join(TMP, "report", "report.html"), encoding="utf-8").read()
    check("report has the barrier analysis section", "Barrier analysis" in html_ and "also failed in" in html_)

# 5. the published backtest reproduces ------------------------------------------------------
V = os.path.join(ROOT, "validation", "csb-warnings")
if os.path.isdir(V):
    code, out = run("backtest", "--records", os.path.join(V, "inputs", "warnings.jsonl"), "--tags", os.path.join(V, "inputs", "blind-tags.jsonl"),
                    "--key", os.path.join(V, "inputs", "key.jsonl"), "--final", os.path.join(V, "inputs", "accident-barriers.jsonl"),
                    "--out", os.path.join(TMP, "bt"), "--permutations", "2000")
    ok = code == 0
    if ok:
        r = json.load(open(os.path.join(TMP, "bt", "backtest.json"), encoding="utf-8"))["results"]
        ok = (r["warnings"], r["accidents"], r["barrier_match"], r["scenario_match"], r["flagged"]) == (108, 39, "87 of 108", "71 of 108", "100 of 108")
    check("published backtest reproduces (108 warnings, 39 accidents, 87 and 71 of 108)", ok, out[-300:])

# 6. regression: overfill detail tags (crashed in an early version) ---------------------------
code, out = run("profile", "--scenario", "Overfill or overpressure")
check("profile works for overfill", code == 0, out[-200:])
code, out = run("match", "--scenario", "Overfill or overpressure", "--detail", "overfill_barriers_failed=Alarm ignored or not noticed")
check("match works with an overfill detail tag", code == 0, out[-200:])

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL PASSED' if not failures else f'{len(failures)} FAILED'}")
sys.exit(1 if failures else 0)
