"""Download the CSB final report for each investigation that had earlier warnings, extract text,
and cut windows around passages that describe earlier incidents. Usage: python -I fetch_csb.py <accidents.csv> <outdir>"""
import csv, html, json, os, re, sys, time, urllib.request

acc, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (process-safety research script)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


rows = [r for r in csv.DictReader(open(acc, encoding="utf-8-sig"))
        if r["source"] == "CSB" and r["earlier_warnings_not_acted_on"] == "True"]
log = []
for r in rows:
    cid = r["id"]
    txt_path = os.path.join(out, f"{cid}.txt")
    if os.path.exists(txt_path) and os.path.getsize(txt_path) > 5000:
        log.append({"id": cid, "status": "cached"}); continue
    try:
        page = get(r["source_url"]).decode("utf-8", "replace")
        links = re.findall(r'href="(/file\.aspx\?DocumentId=\d+)"[^>]*>([^<]*)', page)
        links += [(u, os.path.basename(u)) for u in re.findall(r'href="(/assets/[^"]+\.pdf)[^"]*"', page)]
        def rank(l):
            t = l[1].lower()
            s = 0
            for kw, w in (("final report", 10), ("investigation report", 9), ("case study", 8), ("final", 5), ("report", 3)):
                if kw in t: s += w
            for bad in ("factual", "update", "schedule", "safety bulletin", "news", "recommendation status", "fact sheet", "video"):
                if bad in t: s -= 6
            return s
        links = sorted(links, key=rank, reverse=True)
        if not links:
            log.append({"id": cid, "status": "no pdf link"}); continue
        url = "https://www.csb.gov" + links[0][0]
        pdf = get(url)
        pdf_path = os.path.join(out, f"{cid}.pdf")
        open(pdf_path, "wb").write(pdf)
        from pypdf import PdfReader
        text = "\n".join((p.extract_text() or "") for p in PdfReader(pdf_path).pages)
        open(txt_path, "w", encoding="utf-8").write(text)
        log.append({"id": cid, "status": "ok", "doc": links[0][1].strip(), "url": url, "chars": len(text)})
        time.sleep(1.5)
    except Exception as e:
        log.append({"id": cid, "status": f"error: {e}"})
    print(log[-1], flush=True)
json.dump(log, open(os.path.join(out, "_fetch_log.json"), "w"), indent=1)
