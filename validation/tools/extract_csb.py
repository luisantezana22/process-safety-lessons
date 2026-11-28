"""Extract text from downloaded CSB PDFs and cut windows around passages about earlier incidents.
Usage (run from bt-tools/): python extract_csb.py <rawdir>"""
import json, os, re, sys
from pypdf import PdfReader

raw = sys.argv[1]
KW = re.compile(r"\b(previous(ly)?|prior|earlier|history of|near[- ]miss|had (also )?occurred|recurr|repeated(ly)?|"
                r"again|similar (incident|event|release|fire)|in (19|20)\d\d,|on (January|February|March|April|May|June|July|"
                r"August|September|October|November|December) \d{1,2}, (19|20)\d\d|warning|complain|known (problem|issue))", re.I)
summary = {}
for fn in sorted(os.listdir(raw)):
    if not fn.endswith(".pdf"):
        continue
    cid = fn[:-4]
    try:
        text = "\n".join((p.extract_text() or "") for p in PdfReader(os.path.join(raw, fn)).pages)
    except Exception as e:
        summary[cid] = f"error {e}"
        continue
    text = re.sub(r"[ \t]+", " ", text)
    open(os.path.join(raw, f"{cid}.txt"), "w", encoding="utf-8").write(text)
    # windows: paragraphs (split on blank-ish lines) containing a keyword, with neighbours
    paras = [p.strip() for p in re.split(r"\n\s*\n|\n(?=\d+(\.\d+)+\s)", text) if p and p.strip()]
    if len(paras) < 20:  # pdf text without blank lines: chunk by ~900 chars
        paras = [text[i:i + 900] for i in range(0, len(text), 900)]
    keep = set()
    for i, p in enumerate(paras):
        if KW.search(p):
            keep.update({i - 1, i, i + 1})
    win = "\n\n---\n\n".join(paras[i] for i in sorted(k for k in keep if 0 <= k < len(paras)))
    open(os.path.join(raw, f"{cid}.windows.txt"), "w", encoding="utf-8").write(win)
    summary[cid] = {"chars": len(text), "pages": len(PdfReader(os.path.join(raw, fn)).pages), "window_chars": len(win)}
json.dump(summary, open(os.path.join(raw, "_extract.json"), "w"), indent=1)
print(json.dumps(summary, indent=0)[:3000])
