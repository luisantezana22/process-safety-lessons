"""Verify extracted warnings/barriers against the CSB text and build the backtest input files.
Usage: python build_set.py <csb_raw_dir> <extract_dir> <out_dir> <accidents.csv>"""
import csv, json, os, re, sys, unicodedata

raw, ext, out, acc_path = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
acc = {r["id"]: r for r in csv.DictReader(open(acc_path, encoding="utf-8-sig"))}


def norm(s):
    s = unicodedata.normalize("NFKC", s).lower()
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("–", "-").replace("—", "-")
    s = re.sub(r"-\s*\n\s*", "", s)          # hyphenated line breaks
    s = re.sub(r"[^a-z0-9]+", " ", s)          # keep words only: PDF spacing and punctuation vary
    return s.strip()


texts = {}
def text_of(cid):
    if cid not in texts:
        texts[cid] = norm(open(os.path.join(raw, f"{cid}.txt"), encoding="utf-8").read())
    return texts[cid]


HINDSIGHT = re.compile(r"\b(later|subsequent(ly)?|would (later|eventually)|eventually|went on to|killed|fatal(ity|ities)?|died|death|"
                       r"the (accident|incident|explosion|disaster) (of|on|in)|before the (accident|explosion|fire|release)|CSB|investigation found)\b", re.I)
warnings, finals, problems = [], [], []
for fn in sorted(os.listdir(ext)):
    path = os.path.join(ext, fn)
    if fn.startswith("warnings_") and fn.endswith(".jsonl"):
        for line in open(path, encoding="utf-8"):
            if line.strip():
                w = json.loads(line)
                ok = norm(w["csb_quote"]) in text_of(w["accident_id"])
                hs = HINDSIGHT.findall(w["text"])
                w["_quote_ok"], w["_hindsight"] = ok, [h[0] for h in hs]
                if not ok:
                    problems.append(f"{w['id']}: csb_quote not found in report text")
                if hs:
                    problems.append(f"{w['id']}: possible hindsight words {w['_hindsight']}")
                warnings.append(w)
    if fn.startswith("final_") and fn.endswith(".jsonl"):
        for line in open(path, encoding="utf-8"):
            if line.strip():
                f = json.loads(line)
                keep = []
                for b in f["barriers_failed"]:
                    if norm(b["evidence"]) in text_of(f["accident_id"]):
                        keep.append(b)
                    else:
                        problems.append(f"{f['accident_id']}: barrier evidence not found ({b['barrier']}): {b['evidence'][:60]}")
                f["barriers_failed"] = keep
                finals.append(f)

# warnings flagged by the hindsight scan but checked by hand: the words refer to the earlier event itself
REVIEWED = set(l.split()[0] for l in open(os.path.join(ext, "hindsight_reviewed.txt"), encoding="utf-8") if l.strip())     if os.path.exists(os.path.join(ext, "hindsight_reviewed.txt")) else set()
good = [w for w in warnings if w["_quote_ok"] and (not w["_hindsight"] or w["id"] in REVIEWED)]
with open(os.path.join(out, "records.jsonl"), "w", encoding="utf-8") as f:
    for w in good:  # what the blind tagger sees: id, date and text only
        f.write(json.dumps({"id": w["id"], "date": w.get("date", ""), "text": w["text"], "source": "CSB-documented earlier warning",
                            "words": len(w["text"].split())}, ensure_ascii=False) + "\n")
with open(os.path.join(out, "key.jsonl"), "w", encoding="utf-8") as f:
    for w in good:
        f.write(json.dumps({"id": w["id"], "accident_id": w["accident_id"], "csb_quote": w["csb_quote"]}, ensure_ascii=False) + "\n")
with open(os.path.join(out, "final.jsonl"), "w", encoding="utf-8") as f:
    for x in finals:
        f.write(json.dumps(x, ensure_ascii=False) + "\n")
json.dump({"warnings_total": len(warnings), "warnings_kept": len(good), "accidents_with_warnings": len({w["accident_id"] for w in good}),
           "finals": len(finals), "final_barriers_kept": sum(len(x["barriers_failed"]) for x in finals), "problems": problems},
          open(os.path.join(out, "build_report.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"warnings {len(warnings)}, kept {len(good)}, accidents {len({w['accident_id'] for w in good})}, finals {len(finals)}")
for p in problems:
    print("  ", p)
