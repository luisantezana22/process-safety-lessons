"""Build examples/input-output.html: each example report as the plant wrote it, next to what the skill produced.
Everything is read from the real files (inputs, tags, report), so the page cannot drift from the actual output.
Run: python tools/make_input_output.py"""
import html, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PSL = os.path.join(ROOT, "skills", "incident-tagger", "scripts", "psl.py")
OUT = os.path.join(ROOT, "examples", "outputs", "incident-tagger")
SHOW = ["NM-24-008", "NM-24-003", "shift-logbook-4", "NM-24-002"]
tmp = tempfile.mkdtemp()
subprocess.run([sys.executable, PSL, "ingest", os.path.join(ROOT, "examples", "inputs"), "--out", tmp], check=True, capture_output=True)
recs = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(tmp, "records.jsonl"), encoding="utf-8")}
tags = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(OUT, "tags.jsonl"), encoding="utf-8")}
rep = open(os.path.join(OUT, "report.html"), encoding="utf-8").read()
esc = html.escape


def report_block(rid):
    m = re.search(r"<b>" + re.escape(rid) + r"</b>.*?<p><b>Matching accident pattern:</b>(.*?)</p>(.*?)<table>(.*?)</table>", rep, re.S)
    if not m:
        return None
    pattern = re.sub("<[^>]+>", "", html.unescape(m.group(1))).strip()
    barriers = [re.sub("<[^>]+>", "", html.unescape(x)).strip() for x in re.split(r"<br>", m.group(2)) if x.strip()]
    prec = re.findall(r"<a href='([^']+)'>([^<]+)</a><br><span class=small>([^<]+)</span></td><td>([^<]+)<br><span class=small>([^<]*)</span></td><td class=n>([^<]*)</td>", m.group(3))
    return pattern, barriers, prec


src_name = {"ehs-export.csv": "EHS system export (CSV)", "presque-accidents.xlsx": "French Excel file",
            "shift-logbook.txt": "Shift logbook (text)", "IR-0457.docx": "Word incident report"}
cards = []
for rid in SHOW:
    r, t = recs[rid], tags[rid]
    src = r["source"].split(" row ")[0]
    blk = report_block(rid)
    status_cls = {"held": "held", "failed": "bad", "missing": "bad", "bypassed or degraded": "bad"}
    brows = "".join(f"<tr><td class='{status_cls[b['status']]}'>{esc(b['status'])}</td><td>{esc(b['barrier'])}</td><td><q>{esc(b['evidence'])}</q></td></tr>"
                    for b in t["barriers"])
    chance = t["stopped_by_design"].startswith("No - chance")
    right = [f"<div class='verdict {'luck' if chance else 'design'}'>{'Stopped by LUCK, not by a safeguard' if chance else 'Stopped by a safeguard: ' + esc(t['stopped_by'])}</div>",
             "<table class=kv>"
             f"<tr><th>What it is</th><td>{esc(t['record_type'])} · {esc(t['scenario'])}</td></tr>"
             f"<tr><th>Process safety tier</th><td>{esc(t['pse_tier'])}</td></tr>"
             f"<tr><th>How bad it could have been</th><td>{esc(t['potential_severity'])}</td></tr>"
             f"<tr><th>Summary</th><td>{esc(t['summary'])}</td></tr></table>",
             f"<h4>Safeguards (barriers)</h4><table class=bar><tr><th>Status</th><th>Barrier</th><th>Proof from the report</th></tr>{brows}</table>"]
    if blk:
        pattern, barriers, prec = blk
        right.append(f"<h4>What the accident data says</h4><p class=pat>{esc(pattern)}</p>")
        for b in barriers:
            if b.startswith(("Failed", "Missing", "Bypassed")):
                right.append(f"<p class=pat>{esc(b)}</p>")
        right.append("<ul class=prec>" + "".join(
            f"<li><a href='{esc(u)}' target=_blank>{esc(i)}</a> <span class=muted>{esc(s)} · {esc(d)} dead</span><br>{esc(ti)}<br><span class=muted>{esc(w)}</span></li>"
            for u, i, s, ti, w, d in prec) + "</ul>")
    cards.append(f"""<section class=pair><div class=col><div class=lab>INPUT · {esc(src_name.get(src, src))}</div>
<pre>{esc(r['text'])}</pre></div><div class=arrow>→</div><div class=col><div class=lab>OUTPUT · what the skill writes</div>{''.join(right)}</div></section>""")

summ = json.load(open(os.path.join(OUT, "summary.json"), encoding="utf-8"))
page = f"""<!doctype html><html lang=en><head><meta charset=utf-8><title>Input and output - incident-tagger</title>
<meta name=viewport content="width=device-width, initial-scale=1"><style>
body{{margin:0;font:15px/1.5 -apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:#1d1d1f;background:#f6f5f1}}
header,main{{max-width:1200px;margin:0 auto;padding:24px}} h1{{font-size:28px;margin:0 0 6px}} .lede{{color:#555;max-width:820px;margin:0}}
.steps{{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0 0}} .step{{background:#fff;border:1px solid #e3e1da;border-radius:10px;padding:8px 12px;font-size:14px}}
.pair{{display:grid;grid-template-columns:1fr 36px 1.35fr;gap:10px;align-items:start;background:#fff;border:1px solid #e3e1da;border-radius:14px;padding:16px;margin:18px 0}}
.lab{{font-size:12px;font-weight:700;letter-spacing:.06em;color:#5f6368;margin-bottom:6px}} .arrow{{font-size:28px;color:#999;text-align:center;padding-top:40px}}
pre{{white-space:pre-wrap;font:13.5px/1.5 ui-monospace,Consolas,monospace;background:#f4f3ef;border-radius:8px;padding:12px;margin:0}}
.verdict{{font-weight:700;padding:8px 12px;border-radius:8px;margin-bottom:8px}} .luck{{background:#fde8e6;color:#a5281b}} .design{{background:#e6f4ea;color:#1e6b34}}
table{{border-collapse:collapse;width:100%;font-size:13.5px}} th,td{{text-align:left;vertical-align:top;padding:5px 8px;border-bottom:1px solid #eee}}
.kv th{{width:170px;color:#555;font-weight:600}} .bar th{{background:#f2f2ee}} td.bad{{color:#a5281b;font-weight:700}} td.held{{color:#1e6b34;font-weight:700}}
h4{{margin:14px 0 6px;font-size:14px}} .pat{{margin:4px 0;font-size:13.5px;background:#f7f6f2;border-radius:6px;padding:6px 8px}}
.prec{{margin:6px 0 0;padding-left:18px;font-size:13px}} .prec li{{margin:6px 0}} .muted{{color:#666}} a{{color:#1d4fb8}}
@media (max-width:860px){{.pair{{grid-template-columns:1fr}} .arrow{{display:none}}}}
</style></head><body><header><h1>Input → output</h1>
<p class=lede>Real output of the incident-tagger skill on a fictional plant ("Site North"). Left: the report exactly as it came in.
Right: what the skill wrote. Every safeguard call quotes the report, and every accident linked is real.</p>
<div class=steps><span class=step>17 reports in · 4 files · 2 languages</span><span class=step>{len(summ['stopped_by_chance'])} stopped by luck</span>
<span class=step>{len(summ['tier_1_2_to_verify'])} possible Tier 1/2 to verify</span><span class=step>{len(summ['repeat_assets'])} pump with repeat leaks</span></div></header>
<main>{''.join(cards)}<p class=muted>Full report: <a href="outputs/incident-tagger/report.html">report.html</a> · spreadsheet: outputs/incident-tagger/tagged-reports.csv ·
generated by tools/make_input_output.py from the real files.</p></main></body></html>"""
open(os.path.join(ROOT, "examples", "input-output.html"), "w", encoding="utf-8").write(page)
print("wrote examples/input-output.html")
