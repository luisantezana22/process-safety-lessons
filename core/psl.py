#!/usr/bin/env python3
"""psl.py - Process Safety Lessons toolkit.

One script, no required dependencies (standard library only). Optional:
openpyxl (.xlsx), pypdf (.pdf), python-docx (.docx).

Commands
  selfcheck                       check the bundled accident data loads and matches published figures
  vocab                           print the allowed tag values
  ingest   INPUT... --out DIR     read site reports (csv/xlsx/json/txt/md/pdf/docx/eml, files or folders)
  batches  RECORDS --size N --out DIR   split records for parallel tagging
  merge    TAGS_DIR --out FILE    join tag files written by several taggers
  skeleton RECORDS --out FILE     write one complete tag template per record (start tagging from this)
  validate TAGS --records RECORDS check every tag against the vocabulary and every quote against the text
  report   TAGS --records RECORDS --out DIR [--findings MD] [--site NAME]
  match    [--scenario S] [--phase P] [--equipment E;E] [--hazards H;H] [--keywords k;k] [--detail k=v] [--top N]
  profile  --scenario S [--phase P] [--equipment E]
  backtest --records --tags --key --final --out DIR   blind backtest on documented earlier warnings

Every number this script prints carries its count (n) and the data set it comes from. Shares based on
fewer than MIN_N cases are not shown as percentages.
"""
import argparse, csv, datetime as dt, email, html, io, json, os, re, sys, unicodedata
from collections import Counter, defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.normpath(os.path.join(HERE, "..", "data"))
if not os.path.exists(os.path.join(DATA_DIR, "accidents.csv")):
    DATA_DIR = HERE  # running from core/
ACC_PATH = os.path.join(DATA_DIR, "accidents.csv")
VOCAB_PATH = os.path.join(DATA_DIR, "vocab.json")
MIN_N = 5          # below this, show counts only, never a percentage
DATA_LABEL = "EU eMARS + US CSB accident data (statistics from 645 EU major accidents 1998-2025 and 122 CSB investigations)"
MULTI = {"equipment", "events", "hazards", "root_causes", "fixes_named", "overfill_barriers_failed"}
CHANCE = "Chance / unplanned human detection"
# How the accident data's root-cause and detail tags map to barrier types. Coarse by design: it only maps tags that
# name one barrier. "Missing or failed safeguards", "Safety management / culture" and "Gap in regulation" are not mapped.
ROOT_CAUSE_TO_BARRIER = {
    "Isolation / line opening / lockout": "Isolation and energy control",
    "Hot work control": "Hot work precautions",
    "Dust housekeeping": "Housekeeping (dust, spills, combustibles)",
    "Change not managed": "Management of change",
    "Contractor management": "Contractor control",
    "Emergency planning / response": "Emergency response and rescue",
    "Siting of people / occupied buildings": "Siting and separation of people",
    "Earlier warnings not acted on": "Follow-up of earlier warnings",
    "Hazard not identified": "Hazard identification and risk assessment",
    "Reactive chemistry not understood": "Hazard identification and risk assessment",
    "Equipment integrity / inspection": "Inspection and testing (mechanical integrity)",
    "Corrosion": "Inspection and testing (mechanical integrity)",
    "Procedures / training": "Operating procedure / checklist",
    "Human factors / alarms / HMI": "Alarm and operator response",
    "Design deficiency": "Inherent safety / design",
}
DETAIL_TO_BARRIER = {
    ("overfill_barriers_failed", "Level or pressure reading wrong or failed"): "Process control and operating limits",
    ("overfill_barriers_failed", "High alarm failed or absent"): "Alarm and operator response",
    ("overfill_barriers_failed", "Alarm ignored or not noticed"): "Alarm and operator response",
    ("overfill_barriers_failed", "No independent automatic shutdown"): "Safety instrumented function / interlock / trip",
    ("overfill_barriers_failed", "Relief or overflow inadequate"): "Pressure relief / overflow protection",
    ("overfill_barriers_failed", "Wrong tank or route"): "Equipment and line identification",
    ("overfill_barriers_failed", "Transfer not monitored"): "Operating procedure / checklist",
    ("line_opening_isolation_gap", "Wrong equipment opened"): "Equipment and line identification",
    ("line_opening_isolation_gap", "Not isolated at all"): "Isolation and energy control",
    ("line_opening_isolation_gap", "Single valve leaked or was opened"): "Isolation and energy control",
    ("line_opening_isolation_gap", "Not drained, depressurised or purged"): "Isolation and energy control",
    ("line_opening_isolation_gap", "Isolation removed early or by someone else"): "Isolation and energy control",
    ("hot_work_gas_test", "Not done"): "Atmosphere / gas testing",
    ("hot_work_gas_test", "Done but missed the hazard"): "Atmosphere / gas testing",
}


def accident_barriers(r):
    """Barrier types that failed in an accident, derived from its root-cause and detail tags."""
    out = {ROOT_CAUSE_TO_BARRIER[c] for c in r["root_causes"] if c in ROOT_CAUSE_TO_BARRIER}
    for (k, v), b in DETAIL_TO_BARRIER.items():
        vals = r.get(k) if isinstance(r.get(k), list) else split_multi(r.get(k, "")) if k == "overfill_barriers_failed" else [r.get(k, "")]
        if v in vals:
            out.add(b)
    return out


# barrier types the accident tags can express at all; for the others the data is silent, not zero
DERIVABLE = set(ROOT_CAUSE_TO_BARRIER.values()) | set(DETAIL_TO_BARRIER.values())


def all_barriers(vocab):
    return [b for grp in vocab["barriers"].values() for b in grp]


def not_held(t):
    return [b for b in (t.get("barriers") or []) if b.get("status") != "held" and b.get("barrier") != CHANCE]


BY_CHANCE = "No - chance or an unplanned human action"


def stopped_by_chance(t):
    return t.get("stopped_by_design", "") == BY_CHANCE


DETAIL_KEYS = ["leak_failure_point", "leak_mechanism", "line_opening_what_opened", "line_opening_isolation_gap",
               "overfill_barriers_failed", "hot_work_target", "hot_work_fuel", "hot_work_gas_test"]


# ----------------------------------------------------------------------------- data
def load_vocab():
    with open(VOCAB_PATH, encoding="utf-8") as f:
        return json.load(f)


def split_multi(v):
    if isinstance(v, list):
        return v
    return [s.strip() for s in (v or "").split(";") if s.strip()]


def load_accidents():
    rows = []
    with open(ACC_PATH, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            for k in MULTI:
                r[k] = split_multi(r.get(k, ""))
            r["root_causes"] = [c for c in r["root_causes"] if c]
            try:
                r["deaths"] = int(float(r["deaths"])) if r["deaths"] not in ("", None) else None
            except ValueError:
                r["deaths"] = None
            for b in ("in_comparison_set", "earlier_warnings_not_acted_on", "reached_beyond_site", "non_routine"):
                r[b] = str(r.get(b, "")).strip().lower() == "true"
            rows.append(r)
    return rows


def comparison_set(rows):
    """The like-for-like set used in the published analysis: 645 EU major accidents + 122 CSB investigations."""
    return [r for r in rows if r["in_comparison_set"]]


def pct(k, n):
    if n < MIN_N:
        return f"{k} of {n} (too few to give a %)"
    return f"{round(100 * k / n)}% ({k} of {n})"


def share(k, n):
    return None if n < MIN_N else round(100 * k / n)


# ----------------------------------------------------------------------------- selfcheck
def cmd_selfcheck(a):
    rows = load_accidents()
    vocab = load_vocab()
    comp = comparison_set(rows)
    eu = [r for r in comp if r["region"] == "Europe"]
    us = [r for r in comp if r["region"] == "USA"]
    checks = []

    def chk(name, got, want):
        checks.append((name, got, want, got == want))

    chk("total records", len(rows), 1376)
    chk("EU comparison set (major accidents)", len(eu), 645)
    chk("US CSB investigations", len(us), 122)
    chk("CSB with earlier warnings not acted on", sum(r["earlier_warnings_not_acted_on"] for r in us), 41)
    chk("EU with earlier warnings not acted on", sum(r["earlier_warnings_not_acted_on"] for r in eu), 56)
    chk("deaths in CSB cases with earlier warnings", sum((r["deaths"] or 0) for r in us if r["earlier_warnings_not_acted_on"]), 78)
    lo_eu = [r for r in eu if r["scenario"] == "Opening equipment not isolated"]
    chk("EU line-opening accidents", len(lo_eu), 44)
    # vocabulary integrity: every tag in the data is an allowed value
    bad = Counter()
    for r in rows:
        if r["scenario"] not in vocab["scenario"]: bad["scenario:" + r["scenario"]] += 1
        if r["phase"] not in vocab["phase"]: bad["phase:" + r["phase"]] += 1
        for e in r["equipment"]:
            if e not in vocab["equipment"]: bad["equipment:" + e] += 1
        for h in r["hazards"]:
            if h not in vocab["hazards"]: bad["hazards:" + h] += 1
        for c in r["root_causes"]:
            if c not in vocab["causes"]: bad["cause:" + c] += 1
        if not r["source_url"].startswith("https://"): bad["missing source_url"] += 1
        if r["deaths"] is None: bad["missing deaths"] += 1
    chk("tags outside the vocabulary or missing links", sum(bad.values()), 0)
    ok = all(c[3] for c in checks)
    for name, got, want, passed in checks:
        print(f"[{'OK ' if passed else 'FAIL'}] {name}: {got} (expected {want})")
    if bad:
        print("  details:", dict(bad.most_common(10)))
    print("\nData:", ACC_PATH)
    print("RESULT:", "all checks passed" if ok else "SOME CHECKS FAILED - do not use the outputs until fixed")
    sys.exit(0 if ok else 1)


def cmd_vocab(a):
    print(json.dumps(load_vocab(), indent=1, ensure_ascii=False))


# ----------------------------------------------------------------------------- ingest
# Column roles, with synonyms in English, French, Spanish, Portuguese, German, Italian and Dutch.
ROLE_SYNONYMS = {
    "id": ["id", "ref", "reference", "number", "no", "nr", "num", "record", "incident id", "event id", "case",
           "report no", "numero", "numéro", "número", "nummer", "identifiant", "folio", "codigo", "código", "code"],
    "date": ["date", "occurred", "occurrence", "event date", "incident date", "reported", "fecha", "data",
             "datum", "date de l'événement", "date evenement", "when"],
    "title": ["title", "subject", "short description", "summary", "headline", "titre", "título", "titulo",
              "asunto", "objet", "betreff", "titel", "resumen", "résumé"],
    "description": ["description", "details", "narrative", "what happened", "event description", "descripción",
                    "descripcion", "descrição", "beschreibung", "descrizione", "omschrijving", "texte", "text",
                    "comments", "observation", "observations", "remarks", "detail", "story", "account"],
    "cause": ["cause", "causes", "root cause", "immediate cause", "why", "causa", "causas", "ursache", "causa raíz",
              "cause racine", "contributing factors", "basic cause", "analysis", "analyse", "análisis"],
    "action": ["action", "actions", "corrective", "corrective action", "immediate action", "measures",
               "mesures", "acciones", "medidas", "maßnahmen", "recommendation", "recommendations", "capa"],
    "location": ["location", "area", "unit", "plant", "site", "zone", "lieu", "secteur", "ubicación", "ubicacion",
                 "área", "area", "bereich", "ort", "installation", "department"],
    "asset": ["asset", "equipment", "tag", "equipment tag", "item", "equipo", "équipement", "equipement",
              "anlage", "functional location", "floc", "equipment id", "asset id"],
    "severity": ["severity", "classification", "class", "rating", "risk", "tier", "level", "gravité", "gravite",
                 "severidad", "gravedad", "schwere", "potential", "consequence", "category", "catégorie", "categoria",
                 "type", "event type", "tipo"],
}
TEXT_ROLES = ["title", "description", "cause", "action", "location", "asset", "severity"]


def norm_header(h):
    h = unicodedata.normalize("NFKD", str(h or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", h).strip()


def detect_roles(headers):
    roles = {}
    nh = {h: norm_header(h) for h in headers}
    for role, syns in ROLE_SYNONYMS.items():
        syn_n = [norm_header(s) for s in syns]
        best = None
        for h in headers:
            if h in roles.values():
                continue
            n = nh[h]
            if n in syn_n:
                best = h
                break
            if best is None and any(re.search(r"\b" + re.escape(s) + r"\b", n) for s in syn_n if len(s) > 2):
                best = h
        if best:
            roles[role] = best
    return roles


def read_csv_any(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    sample = txt[:20000]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
        if sample.count(";") > sample.count(","):
            dialect.delimiter = ";"
    rows = list(csv.reader(io.StringIO(txt), dialect))
    return rows


def find_header_row(rows):
    """Exports often start with title lines. The header is the first row with 3+ non-empty cells
    where most cells are text."""
    for i, r in enumerate(rows[:30]):
        cells = [c for c in r if str(c).strip()]
        if len(cells) >= 2 and sum(not re.fullmatch(r"[\d.,/:\- ]+", str(c)) for c in cells) >= 0.7 * len(cells):
            return i
    return 0


def read_xlsx(path):
    try:
        import openpyxl
    except ImportError:
        sys.exit("Reading .xlsx needs openpyxl (pip install openpyxl), or save the sheet as CSV.")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    best = None
    for ws in wb.worksheets:
        rows = [["" if v is None else v for v in r] for r in ws.iter_rows(values_only=True)]
        rows = [r for r in rows if any(str(c).strip() for c in r)]
        if best is None or len(rows) > len(best[1]):
            best = (ws.title, rows)
    return best[1], best[0]


def table_to_records(rows, source, text_cols=None, id_col=None):
    if not rows:
        return [], {}
    h = find_header_row(rows)
    headers = [str(c).strip() or f"col{j+1}" for j, c in enumerate(rows[h])]
    roles = detect_roles(headers)
    if id_col:
        roles["id"] = id_col
    recs = []
    for k, r in enumerate(rows[h + 1:], start=1):
        d = {headers[j]: (r[j] if j < len(r) else "") for j in range(len(headers))}
        if not any(str(v).strip() for v in d.values()):
            continue
        use = text_cols or [c for c in headers if c not in (roles.get("id"), roles.get("date"))]
        parts = []
        for c in use:
            v = d.get(c, "")
            if isinstance(v, (dt.date, dt.datetime)):
                v = v.isoformat()[:10]
            v = str(v).strip()
            if v and v.lower() not in ("nan", "none", "n/a", "-"):
                parts.append(f"{c}: {v}")
        rid = str(d.get(roles.get("id"), "")).strip() if roles.get("id") else ""
        date = d.get(roles.get("date"), "") if roles.get("date") else ""
        if isinstance(date, (dt.date, dt.datetime)):
            date = date.isoformat()[:10]
        recs.append({"id": rid or f"{os.path.splitext(os.path.basename(source))[0]}-{k:04d}",
                     "date": str(date).strip(), "text": "\n".join(parts), "source": f"{os.path.basename(source)} row {k + h + 1}",
                     # words in the free-text values only (not column names, ids or codes)
                     "words": sum(len(str(d.get(roles[r_], "")).split()) for r_ in ("title", "description", "cause", "action") if roles.get(r_))
                              or sum(len(p.split(": ", 1)[-1].split()) for p in parts)})
    return recs, roles


def read_doc_text(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".txt", ".md"):
        return open(path, encoding="utf-8", errors="replace").read()
    if ext == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            sys.exit("Reading .pdf needs pypdf (pip install pypdf).")
        return "\n".join((p.extract_text() or "") for p in PdfReader(path).pages)
    if ext == ".docx":
        try:
            import docx
        except ImportError:
            sys.exit("Reading .docx needs python-docx (pip install python-docx).")
        d = docx.Document(path)
        parts = [p.text for p in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                parts.append(" | ".join(c.text for c in row.cells))
        return "\n".join(parts)
    if ext == ".eml":
        msg = email.message_from_binary_file(open(path, "rb"))
        body = []
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                body.append(part.get_payload(decode=True).decode(part.get_content_charset() or "utf-8", "replace"))
        return f"Subject: {msg.get('Subject', '')}\nDate: {msg.get('Date', '')}\n" + "\n".join(body)
    return None


def split_multi_report_text(text, base):
    """A single text file may hold many reports (e.g. a logbook). Split on lines that look like
    a new entry: 'Report 12', 'NM-2024-003', '#5', or '---'."""
    pat = re.compile(r"^(?:-{3,}|={3,}|(?:report|incident|near[ -]?miss|event|entry|record|NM|IR|INC)[\s#:-]*[A-Z0-9-]*\d+\b.*)$",
                     re.I | re.M)
    marks = [m.start() for m in pat.finditer(text)]
    if len(marks) < 2:
        return [(base, text)]
    chunks = []
    bounds = marks + [len(text)]
    header = text[:marks[0]].strip()  # e.g. "Shift log - Unit 400 - week 22": context every entry needs
    if header and len(header.split()) <= 40:
        header = "[" + " ".join(header.split()) + "]\n"
    else:
        header = ""
    for i in range(len(marks)):
        chunk = text[bounds[i]:bounds[i + 1]].strip().strip("-=").strip()
        if len(chunk.split()) >= 5:
            first = chunk.splitlines()[0]
            m = re.search(r"[A-Z]{1,4}[-\s]?\d[\w-]*|\d+", first)
            chunks.append((f"{base}-{m.group(0).replace(' ', '') if m else i + 1}", header + chunk))
    return chunks or [(base, text)]


def iter_input_files(inputs):
    for p in inputs:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                for f in sorted(files):
                    yield os.path.join(root, f)
        else:
            yield p


def cmd_ingest(a):
    os.makedirs(a.out, exist_ok=True)
    records, notes, roles_seen = [], [], {}
    text_cols = [c.strip() for c in a.text_cols.split(";")] if a.text_cols else None
    for path in iter_input_files(a.inputs):
        ext = os.path.splitext(path)[1].lower()
        try:
            if ext in (".csv", ".tsv"):
                recs, roles = table_to_records(read_csv_any(path), path, text_cols, a.id_col)
                roles_seen[os.path.basename(path)] = roles
            elif ext in (".xlsx", ".xlsm"):
                rows, sheet = read_xlsx(path)
                recs, roles = table_to_records(rows, path, text_cols, a.id_col)
                roles_seen[f"{os.path.basename(path)} [{sheet}]"] = roles
            elif ext in (".json", ".jsonl"):
                txt = open(path, encoding="utf-8-sig").read()
                items = [json.loads(l) for l in txt.splitlines() if l.strip()] if ext == ".jsonl" else json.loads(txt)
                if isinstance(items, dict):
                    items = next((v for v in items.values() if isinstance(v, list)), [items])
                hdr = sorted({k for it in items for k in it})
                rows = [hdr] + [[it.get(k, "") for k in hdr] for it in items]
                recs, roles = table_to_records(rows, path, text_cols, a.id_col)
                roles_seen[os.path.basename(path)] = roles
            elif ext in (".txt", ".md", ".pdf", ".docx", ".eml"):
                text = read_doc_text(path) or ""
                base = os.path.splitext(os.path.basename(path))[0]
                parts = split_multi_report_text(text, base) if not a.one_per_file else [(base, text)]
                recs = [{"id": rid, "date": find_date_in_text(t), "text": t.strip(), "source": os.path.basename(path)} for rid, t in parts]
                roles_seen[os.path.basename(path)] = {"records": len(recs), "split": "one per entry" if len(recs) > 1 else "whole file",
                                                      "date": "first date found in the text"}
            elif ext == ".xls":
                notes.append(f"SKIPPED {path}: old .xls format - open it and save as .xlsx or .csv")
                continue
            elif ext == ".msg":
                notes.append(f"SKIPPED {path}: Outlook .msg - save the email as .eml or .txt")
                continue
            else:
                notes.append(f"SKIPPED {path}: unsupported file type")
                continue
        except Exception as e:  # keep going, report the problem
            notes.append(f"ERROR reading {path}: {e}")
            continue
        if ext == ".pdf" and recs and sum(len(r["text"]) for r in recs) < 50:
            notes.append(f"WARNING {path}: almost no text extracted - it may be a scanned image; OCR it first")
        records.extend(recs)

    # sanity checks ---------------------------------------------------------
    seen_ids, seen_text = Counter(), {}
    issues = Counter()
    for r in records:
        seen_ids[r["id"]] += 1
    used = Counter()
    for r in records:
        if seen_ids[r["id"]] > 1:
            used[r["id"]] += 1
            if used[r["id"]] > 1:  # keep the first one as is, number the others
                issues["duplicate id (later copies renamed)"] += 1
                r["id"] = f"{r['id']}__{used[r['id']]}"
        words = r.get("words") or len(r["text"].split())
        r["words"] = words
        key = re.sub(r"\W+", " ", r["text"].lower()).strip()
        if key in seen_text:
            r["duplicate_of"] = seen_text[key]
            issues["exact duplicate text"] += 1
        else:
            seen_text[key] = r["id"]
        if words < 8:
            issues["very short (<8 words): will be tagged low confidence"] += 1
        r["date_iso"] = iso_date(r["date"]) if r["date"] else ""
        if r["date"] and not re.match(r"^\d{4}-\d{2}-\d{2}$", r["date_iso"]):
            issues["date could not be converted to YYYY-MM-DD (kept as written)"] += 1
        if r["date"]:
            y = re.search(r"(19|20)\d\d", str(r["date"]))
            if not y:
                issues["date not recognised"] += 1
            elif int(y.group(0)) > dt.date.today().year:
                issues["date in the future"] += 1
    records = [r for r in records if r["words"] > 0]
    out = os.path.join(a.out, "records.jsonl")
    with open(out, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    words = sorted(r["words"] for r in records) or [0]
    rep = {"records": len(records), "files_column_roles": roles_seen, "issues": dict(issues), "notes": notes,
           "words_median": words[len(words) // 2], "words_min": words[0], "words_max": words[-1],
           "duplicates": [r["id"] for r in records if r.get("duplicate_of")]}
    json.dump(rep, open(os.path.join(a.out, "ingest_report.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"Wrote {len(records)} records to {out}")
    for k, v in roles_seen.items():
        print(f"  {k}: detected columns {v}")
    for k, v in issues.items():
        print(f"  CHECK: {v} x {k}")
    for n in notes:
        print("  " + n)
    print(f"  words per record: median {rep['words_median']}, min {rep['words_min']}, max {rep['words_max']}")


def cmd_batches(a):
    recs = [json.loads(l) for l in open(a.records, encoding="utf-8") if l.strip()]
    recs = [r for r in recs if not r.get("duplicate_of")]
    os.makedirs(a.out, exist_ok=True)
    n = 0
    for i in range(0, len(recs), a.size):
        n += 1
        with open(os.path.join(a.out, f"batch_{n:03d}.jsonl"), "w", encoding="utf-8") as f:
            for r in recs[i:i + a.size]:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(recs)} records (duplicates removed) in {n} batches of up to {a.size} -> {a.out}")


def cmd_merge(a):
    rows, seen = [], set()
    files = sorted(f for f in os.listdir(a.tags_dir) if f.endswith(".jsonl"))
    for fn in files:
        for line in open(os.path.join(a.tags_dir, fn), encoding="utf-8"):
            if line.strip():
                t = json.loads(line)
                if t["id"] in seen:
                    continue
                seen.add(t["id"])
                rows.append(t)
    with open(a.out, "w", encoding="utf-8") as f:
        for t in rows:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    print(f"Merged {len(rows)} tag rows from {len(files)} files -> {a.out}")


# ----------------------------------------------------------------------------- validate
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
MONTHS.update({"janv": 1, "fev": 2, "fevr": 2, "mars": 3, "avr": 4, "mai": 5, "juin": 6, "juil": 7, "aout": 8, "sept": 9,
               "ene": 1, "abr": 4, "ago": 8, "dic": 12, "dez": 12, "okt": 10, "mrz": 3, "giu": 6, "lug": 7, "ott": 10})


def iso_date(v, dayfirst=True):
    """Best-effort ISO date (YYYY-MM-DD); day-first for numeric dates. Returns the input unchanged if unsure."""
    s = str(v or "").strip()
    if not s:
        return ""
    m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        return f"{int(m[1]):04d}-{int(m[2]):02d}-{int(m[3]):02d}"
    m = re.match(r"^(\d{1,2})[/.-](\d{1,2})[/.-](\d{2,4})", s)
    if m:
        a_, b_, y = int(m[1]), int(m[2]), int(m[3])
        y = y + 2000 if y < 100 else y
        d, mo = (a_, b_) if dayfirst else (b_, a_)
        if mo > 12 and d <= 12:
            d, mo = mo, d
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}"
    t = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    m = re.search(r"(\d{1,2})(?:st|nd|rd|th|er)?\s+([a-z]{3,})\.?\s+(\d{4})", t)
    if m:
        mo = MONTHS.get(m[2][:4]) or MONTHS.get(m[2][:3])
        if mo:
            return f"{int(m[3]):04d}-{mo:02d}-{int(m[1]):02d}"
    return s


def find_date_in_text(text):
    m = re.search(r"\b(\d{4}-\d{1,2}-\d{1,2}|\d{1,2}[/.]\d{1,2}[/.]\d{2,4}|\d{1,2}(?:st|nd|rd|th|er)?\s+[A-Za-z\u00e9\u00fb]{3,}\.?\s+\d{4})\b", text)
    if m:
        d = iso_date(m.group(1))
        if re.match(r"^\d{4}-\d{2}-\d{2}$", d):
            return d
    return ""


def norm_txt(s):
    s = unicodedata.normalize("NFKC", str(s)).lower()
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", s).strip()


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8-sig") if l.strip()]


REQUIRED_TAG_KEYS = ["id", "date", "asset", "area", "summary", "site_code", "record_type", "pse_tier", "loss_of_containment",
                     "potential_severity", "phase", "scenario", "equipment", "hazards", "potential_events", "causes", "detail",
                     "keywords", "repeat_mentioned", "evidence", "confidence", "notes", "barriers", "stopped_by", "stopped_by_design"]


def cmd_skeleton(a):
    """Write one complete tag template per record (duplicates skipped) so the tagger only fills values."""
    recs = [r for r in load_jsonl(a.records) if not r.get("duplicate_of")]
    with open(a.out, "w", encoding="utf-8") as f:
        for r in recs:
            t = {"id": r["id"], "date": r.get("date_iso") or r.get("date", ""), "asset": "", "area": "", "summary": "", "site_code": "",
                 "record_type": "", "pse_tier": "", "loss_of_containment": "", "potential_severity": "", "phase": "", "scenario": "",
                 "equipment": [], "hazards": [], "potential_events": [], "causes": [], "detail": {}, "keywords": [],
                 "repeat_mentioned": False, "evidence": {"scenario": ""}, "confidence": "", "notes": "",
                 "barriers": [], "stopped_by": "Not stated", "stopped_by_design": "Not stated"}
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    print(f"Wrote {len(recs)} templates to {a.out} (duplicates skipped). Fill every value; keep the keys.")


def validate_tags(tags, records, vocab):
    rec = {r["id"]: r for r in records}
    so = vocab["site_only"]
    errs, warns = [], []

    def one(t, key, allowed):
        v = t.get(key)
        if v not in allowed:
            errs.append(f"{t.get('id')}: {key}={v!r} is not an allowed value")

    def many(t, key, allowed, required=True):
        v = t.get(key)
        if not isinstance(v, list):
            errs.append(f"{t.get('id')}: {key} must be a list")
            return
        if required and not v:
            errs.append(f"{t.get('id')}: {key} is empty")
        for x in v:
            if x not in allowed:
                errs.append(f"{t.get('id')}: {key} value {x!r} is not allowed")

    tagged = set()
    for t in tags:
        tid = t.get("id")
        if tid not in rec:
            errs.append(f"{tid}: no record with this id")
            continue
        tagged.add(tid)
        one(t, "record_type", so["record_type"])
        one(t, "pse_tier", so["pse_tier"])
        one(t, "loss_of_containment", so["loss_of_containment"])
        one(t, "potential_severity", so["potential_severity"])
        one(t, "phase", vocab["phase"])
        one(t, "scenario", vocab["scenario"])
        one(t, "confidence", so["confidence"])
        many(t, "equipment", vocab["equipment"])
        many(t, "hazards", vocab["hazards"], required=False)
        many(t, "potential_events", vocab["events"], required=False)
        many(t, "causes", vocab["causes"], required=False)
        det = t.get("detail") or {}
        for k, v in det.items():
            if k not in vocab["detail"]:
                errs.append(f"{tid}: unknown detail key {k}")
                continue
            if vocab["detail_applies_to"][k] != t.get("scenario"):
                errs.append(f"{tid}: detail {k} only applies to scenario '{vocab['detail_applies_to'][k]}'")
            vals = v if isinstance(v, list) else [v]
            for x in vals:
                if x not in vocab["detail"][k]:
                    errs.append(f"{tid}: detail {k}={x!r} not allowed")
        # conservative-rule checks
        if t.get("loss_of_containment") == "Yes" and t.get("pse_tier") in ("Not a process safety event", "Tier 4 - operating discipline / management system"):
            errs.append(f"{tid}: a loss of containment cannot be '{t.get('pse_tier')}' (API RP 754: LOPC is Tier 1, 2 or 3)")
        if t.get("loss_of_containment") == "Yes" and t.get("record_type") in ("Near miss", "Unsafe condition / observation", "Equipment damage"):
            errs.append(f"{tid}: a loss of containment is a 'Process safety event' (or 'Injury / illness' / 'Environmental release' if that is the main outcome), not '{t.get('record_type')}'")
        if t.get("record_type") == "Process safety event" and t.get("pse_tier") == "Not a process safety event":
            errs.append(f"{tid}: record_type and pse_tier contradict each other")
        # evidence: every quote must be in the source text
        missing_keys = [k for k in REQUIRED_TAG_KEYS if k not in t]
        if missing_keys:
            errs.append(f"{tid}: missing keys {missing_keys} (use psl.py skeleton to start from a complete template)")
        ev = t.get("evidence") or {}
        src = norm_txt(rec[tid]["text"])
        # 'Not stated' needs no quote; every other detail value does
        need = ["scenario"] + [k for k, v in det.items() if not all(x == "Not stated" for x in (v if isinstance(v, list) else [v]))]
        if t.get("repeat_mentioned"):
            need.append("repeat_mentioned")
        if t.get("pse_tier", "").startswith(("Tier 1", "Tier 3 - LOPC")):
            need.append("loss_of_containment")
        for k in need:
            if k not in ev or not str(ev.get(k, "")).strip():
                if t.get("scenario") == "Other or unclear" and k == "scenario":
                    continue
                errs.append(f"{tid}: missing evidence quote for {k}")
        for k, q in ev.items():
            qs = q if isinstance(q, list) else [q]
            for qq in qs:
                if qq and norm_txt(qq) not in src:
                    errs.append(f"{tid}: evidence for {k} is not found word-for-word in the report: {qq[:70]!r}")
        # barriers: every barrier is in the vocabulary, has a status and a quote found in the report
        allb = all_barriers(vocab)
        bl = t.get("barriers")
        if not isinstance(bl, list):
            errs.append(f"{tid}: barriers must be a list")
            bl = []
        for b in bl:
            nm = b.get("barrier")
            if nm not in allb:
                errs.append(f"{tid}: barrier {nm!r} is not an allowed barrier type")
            if b.get("status") not in vocab["barrier_status"]:
                errs.append(f"{tid}: barrier {nm!r} has status {b.get('status')!r}; use one of {vocab['barrier_status']}")
            if nm == CHANCE and b.get("status") != "held":
                errs.append(f"{tid}: '{CHANCE}' can only be 'held' (it is what stopped the event)")
            q = str(b.get("evidence", "")).strip()
            if not q:
                errs.append(f"{tid}: barrier {nm!r} has no evidence quote")
            elif norm_txt(q) not in src:
                errs.append(f"{tid}: evidence for barrier {nm!r} is not found word-for-word in the report: {q[:70]!r}")
        one(t, "stopped_by_design", so["stopped_by_design"])
        sb = t.get("stopped_by", "Not stated")
        held = {b.get("barrier") for b in bl if b.get("status") == "held"}
        if sb != "Not stated" and sb not in held:
            errs.append(f"{tid}: stopped_by {sb!r} must be one of the barriers tagged 'held' (or 'Not stated')")
        if sb == CHANCE and t.get("stopped_by_design", "") != BY_CHANCE:
            errs.append(f"{tid}: stopped by chance, so stopped_by_design must be 'No - chance or an unplanned human action'")
        if t.get("stopped_by_design", "").startswith("Yes") and sb in ("Not stated", CHANCE):
            errs.append(f"{tid}: stopped_by_design says a planned barrier stopped it; name that barrier in stopped_by")
        if t.get("record_type") in ("Near miss", "Process safety event") and t.get("scenario") != "Other or unclear" and not bl:
            warns.append(f"{tid}: no barriers tagged - the barrier analysis cannot use this report")
        if rec[tid].get("words", 99) < 8 and t.get("confidence") == "high":
            warns.append(f"{tid}: very short report tagged high confidence - lowered to low")
            t["confidence"] = "low"
    missing = [i for i, r in rec.items() if i not in tagged and not r.get("duplicate_of")]
    for m in missing:
        errs.append(f"{m}: record was not tagged")
    return errs, warns


def cmd_validate(a):
    vocab = load_vocab()
    tags, records = load_jsonl(a.tags), load_jsonl(a.records)
    errs, warns = validate_tags(tags, records, vocab)
    for w in warns:
        print("WARN ", w)
    for e in errs:
        print("ERROR", e)
    print(f"\n{len(tags)} tag rows checked: {len(errs)} errors, {len(warns)} warnings")
    print("RESULT:", "valid" if not errs else "fix the errors above and run validate again")
    sys.exit(1 if errs else 0)


# ----------------------------------------------------------------------------- matching
def case_facts(r):
    return {"id": r["id"], "source": r["source"], "region": r["region"], "year": r["year"], "title": r["title"],
            "scenario": r["scenario"], "phase": r["phase"], "equipment": r["equipment"], "deaths": r["deaths"],
            "what_happened": r["what_happened"] or "", "lesson": r["lesson"] or "", "url": r["source_url"],
            "in_comparison_set": r["in_comparison_set"],
            "tag_confidence": r["tag_confidence"] or ("investigation" if r["source"] == "CSB" else "")}


def score_case(r, q):
    s, why = 0.0, []
    if q.get("scenario") and r["scenario"] == q["scenario"]:
        s += 4; why.append("same scenario")
    if q.get("phase") and r["phase"] == q["phase"]:
        s += 2; why.append("same job phase")
    eq = set(q.get("equipment") or []) & set(r["equipment"])
    if eq:
        s += 1.5 * min(len(eq), 2); why.append("equipment: " + ", ".join(sorted(eq)))
    hz = set(q.get("hazards") or []) & set(r["hazards"])
    if hz:
        s += 1.0 * min(len(hz), 2); why.append("hazard: " + ", ".join(sorted(hz)))
    has_detail = any(r.get(k) for k in DETAIL_KEYS)
    for k, v in (q.get("detail") or {}).items():
        rv = split_multi(r.get(k, "")) if k == "overfill_barriers_failed" else [r.get(k, "")]
        if v in rv:
            s += 2; why.append(f"{k.replace('_', ' ')}: {v}")
        elif r["source"] == "CSB" and not has_detail and r["scenario"] == q.get("scenario"):
            s += 1  # CSB cases carry no detail tags; partial credit so US cases are not pushed out
    blob = " ".join([r["title"], r["what_happened"] or "", r["lesson"] or ""]).lower()
    for kw in q.get("keywords") or []:
        kw = kw.strip().lower()
        if kw and re.search(r"\b" + re.escape(kw), blob):
            s += 4; why.append(f"mentions '{kw}'")
    if s == 0:
        return 0, why
    if r["deaths"]:
        s += 0.5
    if r["source"] == "CSB":
        s += 0.3  # full investigations: more detail to learn from
    if r["tag_confidence"] == "low":
        s -= 0.5
    return s, why


def match_cases(rows, q, top=8, exclude=()):
    scored = []
    for r in rows:
        if r["id"] in exclude:
            continue
        s, why = score_case(r, q)
        if s > 0:
            scored.append((s, r, why))
    scored.sort(key=lambda x: (-x[0], -(x[1]["deaths"] or 0), x[1]["id"]))
    out = []
    for s, r, why in scored[:top]:
        f = case_facts(r)
        f["match_score"] = round(s, 1)
        f["why_matched"] = why
        out.append(f)
    return out


def parse_q(a):
    q = {"scenario": a.scenario, "phase": a.phase,
         "equipment": split_multi(a.equipment), "hazards": split_multi(a.hazards),
         "keywords": split_multi(a.keywords), "detail": {}}
    for d in a.detail or []:
        k, _, v = d.partition("=")
        q["detail"][k.strip()] = v.strip()
    vocab = load_vocab()
    for k in ("scenario", "phase"):
        if q[k] and q[k] not in vocab[k]:
            sys.exit(f"{k} {q[k]!r} is not allowed. Run: psl.py vocab")
    for e in q["equipment"]:
        if e not in vocab["equipment"]:
            sys.exit(f"equipment {e!r} is not allowed")
    for h in q["hazards"]:
        if h not in vocab["hazards"]:
            sys.exit(f"hazard {h!r} is not allowed")
    return q


def cmd_match(a):
    rows = load_accidents()
    res = match_cases(rows, parse_q(a), a.top)
    print(json.dumps({"data": DATA_LABEL, "query": vars(a) | {"func": None}, "n_results": len(res), "cases": res},
                     indent=1, ensure_ascii=False, default=str))


def profile(rows, scenario=None, phase=None, equipment=None):
    comp = comparison_set(rows)
    sel = [r for r in comp if (not scenario or r["scenario"] == scenario) and (not phase or r["phase"] == phase)
           and (not equipment or equipment in r["equipment"])]
    out = {"data": "EU eMARS + US CSB comparison set (645 EU major accidents 1998-2025 + 122 CSB investigations)",
           "filter": {"scenario": scenario, "phase": phase, "equipment": equipment}, "n": len(sel)}
    for reg in ("Europe", "USA"):
        s = [r for r in sel if r["region"] == reg]
        n = len(s)
        fatal = sum(1 for r in s if (r["deaths"] or 0) > 0)
        out[reg] = {"n": n, "with_deaths": pct(fatal, n), "with_deaths_k": fatal,
                    "deaths_total": sum(r["deaths"] or 0 for r in s),
                    "reached_beyond_site": pct(sum(r["reached_beyond_site"] for r in s), n),
                    "earlier_warnings_not_acted_on": pct(sum(r["earlier_warnings_not_acted_on"] for r in s), n)}
    n = len(sel)
    cc = Counter(c for r in sel for c in r["root_causes"])
    out["top_root_causes"] = [{"cause": c, "share": pct(k, n)} for c, k in cc.most_common(6)]
    fc = Counter(c for r in sel for c in r["fixes_named"])
    out["fixes_named"] = [{"fix": c, "share": pct(k, n)} for c, k in fc.most_common(6)]
    ec = Counter(c for r in sel for c in r["equipment"])
    out["top_equipment"] = [{"equipment": c, "share": pct(k, n)} for c, k in ec.most_common(5)]
    pc = Counter(r["phase"] for r in sel)
    out["top_phases"] = [{"phase": c, "share": pct(k, n)} for c, k in pc.most_common(5)]
    cw = Counter(r.get("contractor_doing_work") for r in sel if r.get("contractor_doing_work") in ("Yes", "No"))
    if cw:
        out["contractor_doing_work"] = {"Yes": cw.get("Yes", 0), "No": cw.get("No", 0),
                                        "note": "EU detail set only; most reports do not say", "yes_share_of_stated": pct(cw.get("Yes", 0), sum(cw.values()))}
    det = {}
    for k in DETAIL_KEYS:
        vals = [r for r in sel if r.get(k)]
        if not vals:
            continue
        c = Counter(v for r in vals for v in (split_multi(r[k]) if k == "overfill_barriers_failed" else [r[k]]))
        det[k] = {"n_reports_with_this_detail": len(vals), "note": "EU only; about two thirds low confidence",
                  "values": [{"value": v, "count": pct(x, len(vals))} for v, x in c.most_common()]}
    if det:
        out["detail_tags"] = det
    if n < MIN_N:
        out["warning"] = f"Only {n} matching accidents - treat any pattern as anecdotal."
    return out


def cmd_profile(a):
    print(json.dumps(profile(load_accidents(), a.scenario, a.phase, a.equipment), indent=1, ensure_ascii=False))


# ----------------------------------------------------------------------------- report
CSS = """
body{font:15px/1.5 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;color:#1d1d1f;max-width:1040px;margin:32px auto;padding:0 20px;background:#fafaf8}
h1{font-size:28px;margin:0 0 4px}h2{font-size:20px;margin:36px 0 8px;border-bottom:2px solid #1d1d1f;padding-bottom:4px}
h3{font-size:16px;margin:20px 0 6px}.sub{color:#666;margin:0 0 20px}.box{background:#fff;border:1px solid #ddd;border-radius:8px;padding:14px 18px;margin:12px 0}
.warn{background:#fff6e5;border-color:#f0c36d}.crit{border-left:5px solid #c0392b}
table{border-collapse:collapse;width:100%;font-size:13.5px;background:#fff}th,td{border-bottom:1px solid #e5e5e5;padding:6px 8px;text-align:left;vertical-align:top}
th{background:#f2f2ee;font-weight:600}td.n{text-align:right;white-space:nowrap}.bar{display:inline-block;height:10px;border-radius:2px;vertical-align:middle}
.b-site{background:#2f6fde}.b-eu{background:#e8891c}.b-us{background:#c0392b}.small{font-size:12.5px;color:#555}.tag{display:inline-block;background:#eef;border-radius:3px;padding:0 5px;margin:1px;font-size:12px}
a{color:#1d4fb8}q{font-style:italic;color:#333}.kpi{display:inline-block;margin-right:28px}.barriers{background:#f7f6f2;border-radius:6px;padding:8px 10px;margin:6px 0 10px;font-size:13.5px}.flag{color:#c0392b}.kpi b{font-size:24px;display:block}
@media print{body{background:#fff;margin:0}.box{break-inside:avoid}}
"""


def esc(s):
    return html.escape(str(s if s is not None else ""))


def md_to_html(md):
    out, in_ul = [], False
    for line in md.splitlines():
        l = line.rstrip()
        b = esc(l)
        b = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", b)
        b = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', b)
        if re.match(r"^\s*[-*] ", l):
            if not in_ul:
                out.append("<ul>"); in_ul = True
            out.append("<li>" + re.sub(r"^\s*[-*] ", "", b) + "</li>")
            continue
        if in_ul:
            out.append("</ul>"); in_ul = False
        if l.startswith("### "):
            out.append(f"<h3>{b[4:]}</h3>")
        elif l.startswith("## "):
            out.append(f"<h3>{b[3:]}</h3>")
        elif l.strip():
            out.append(f"<p>{b}</p>")
    if in_ul:
        out.append("</ul>")
    return "\n".join(out)


def bar(p, cls):
    if p is None:
        return ""
    return f'<span class="bar {cls}" style="width:{max(2, p * 1.6):.0f}px"></span> '


def compare_table(label, site_counts, n_site, base_eu, base_us, key_order, fatal=None):
    rows = []
    for k in key_order:
        s = site_counts.get(k, 0)
        e = base_eu.get(k, 0)
        u = base_us.get(k, 0)
        if not (s or e or u):
            continue
        rows.append((k, s, e, u))
    rows.sort(key=lambda x: (-x[1], -(x[2] + x[3])))
    h = [f"<table><tr><th>{esc(label)}</th><th>Your reports (n={n_site})</th><th>EU accidents (n=645)</th><th>US CSB (n=122)</th>"
         + ("<th>Accidents with a death</th>" if fatal else "") + "</tr>"]
    for k, s, e, u in rows:
        ps, pe, pu = share(s, n_site), round(100 * e / 645), round(100 * u / 122)
        cell_s = f"{bar(ps, 'b-site') if s >= MIN_N else ''}{s} of {n_site}" if ps is not None else f"{s}"
        h.append(f"<tr><td>{esc(k)}</td><td class=n>{cell_s}</td><td class=n>{bar(pe, 'b-eu')}{pe}% ({e})</td>"
                 f"<td class=n>{bar(pu, 'b-us')}{pu}% ({u})</td>" + (f"<td class=n>{esc(fatal.get(k, ''))}</td>" if fatal else "") + "</tr>")
    h.append("</table>")
    return "\n".join(h)


def cmd_report(a):
    vocab = load_vocab()
    rows = load_accidents()
    comp = comparison_set(rows)
    eu = [r for r in comp if r["region"] == "Europe"]
    us = [r for r in comp if r["region"] == "USA"]
    tags, records = load_jsonl(a.tags), load_jsonl(a.records)
    errs, warns = validate_tags(tags, records, vocab)
    if errs and not a.allow_invalid:
        print("Tags are not valid - run validate first. First errors:")
        for e in errs[:15]:
            print("  ", e)
        sys.exit(1)
    rec = {r["id"]: r for r in records}
    n = len(tags)
    os.makedirs(a.out, exist_ok=True)

    # baseline lookups ------------------------------------------------------
    def fatal_stat(sel):
        k = sum(1 for r in sel if (r["deaths"] or 0) > 0)
        return k, len(sel)

    scen_fatal = {s: fatal_stat([r for r in comp if r["scenario"] == s]) for s in vocab["scenario"]}
    fatal_txt = {s: (f"{scen_fatal[s][0]} of {scen_fatal[s][1]}" if scen_fatal[s][1] else "") for s in vocab["scenario"]}

    def best_pattern(t):
        """Most specific accident pattern with enough cases (n >= MIN_N) that matches this record."""
        cands = []
        sc = t["scenario"]
        for k, v in (t.get("detail") or {}).items():
            for vv in (v if isinstance(v, list) else [v]):
                if vv in ("Not stated", "Other"):
                    continue
                sel = [r for r in rows if r["scenario"] == sc and vv in (split_multi(r.get(k, "")) if k == "overfill_barriers_failed" else [r.get(k, "")])]
                if len(sel) >= MIN_N:
                    cands.append((f"{sc} + {k.replace('_', ' ')}: {vv}", sel))
        for e in t["equipment"]:
            sel = [r for r in comp if r["scenario"] == sc and e in r["equipment"]]
            if len(sel) >= MIN_N:
                cands.append((f"{sc} + {e}", sel))
        sel = [r for r in comp if r["scenario"] == sc]
        if len(sel) >= MIN_N:
            cands.append((sc, sel))
        if not cands:
            return None
        # conservative and order-independent: show the matching pattern with the highest share of deaths
        scored = []
        for label, sel in cands:
            k, nn = fatal_stat(sel)
            scored.append((k / nn, nn, label, k))
        scored.sort(key=lambda x: (-x[0], -x[1], x[2]))
        share_, nn, label, k = scored[0]
        k0, n0 = fatal_stat([r for r in comp if r["scenario"] == sc])
        return {"pattern": label, "n": nn, "with_deaths": k, "share": round(100 * share_),
                "scenario_with_deaths": k0, "scenario_n": n0}

    # watchlist -------------------------------------------------------------
    sev_rank = {v: i for i, v in enumerate(vocab["site_only"]["potential_severity"])}
    sev_rank["Cannot tell"] = 2  # unknown potential ranks with Serious, not below Minor

    def high_pot(t):
        return t["pse_tier"].startswith("Tier 1/2") or t.get("potential_severity", "").startswith(("Catastrophic", "Major"))

    watch, unmatched = [], []
    for t in tags:
        bp = best_pattern(t) if t["scenario"] != "Other or unclear" else None
        if not bp:
            if high_pot(t) or stopped_by_chance(t):
                unmatched.append(t)
            continue
        q = {"scenario": t["scenario"], "phase": t["phase"], "equipment": t["equipment"], "hazards": t.get("hazards", []),
             "detail": {k: (v[0] if isinstance(v, list) else v) for k, v in (t.get("detail") or {}).items()},
             "keywords": t.get("keywords", [])}
        prec = match_cases(rows, q, top=3)
        # barrier insight: for each barrier that did not hold, how often it also failed in accidents of this scenario
        same = [r for r in comp if r["scenario"] == t["scenario"]]
        binfo = []
        for b in not_held(t)[:3]:
            if b["barrier"] not in DERIVABLE:
                binfo.append({"barrier": b["barrier"], "status": b["status"], "k": None, "n": len(same), "examples": []})
                continue
            hit = [r for r in same if b["barrier"] in accident_barriers(r)]
            ex = sorted(hit, key=lambda r: (-(r["deaths"] or 0), r["id"]))[:2]
            binfo.append({"barrier": b["barrier"], "status": b["status"], "k": len(hit), "n": len(same),
                          "examples": [(r["id"], r["source_url"], r["deaths"]) for r in ex]})
        watch.append({"t": t, "bp": bp, "prec": prec, "binfo": binfo})
    # Priority watchlist: possible Tier 1/2, major/catastrophic potential, or a pattern where someone died in >= WATCH_SHARE% of
    # accidents. Purely occupational minor events never qualify. Everything else that matched is listed compactly.
    WATCH_SHARE = 25

    def priority(w):
        t = w["t"]
        if t["pse_tier"] == "Not a process safety event" and t.get("potential_severity") == "Minor":
            return False
        return high_pot(t) or stopped_by_chance(t) or w["bp"]["share"] >= WATCH_SHARE
    # order: possible Tier 1/2 first, then potential severity, then the deadliness of the matching pattern
    watch.sort(key=lambda w: (not w["t"]["pse_tier"].startswith("Tier 1/2"), not stopped_by_chance(w["t"]), sev_rank.get(w["t"].get("potential_severity"), 9),
                              -w["bp"]["share"], w["t"]["id"]))
    other_matched = [w for w in watch if not priority(w)]
    watch = [w for w in watch if priority(w)]

    def barrier_html(w):
        t = w["t"]
        held = [b for b in (t.get("barriers") or []) if b.get("status") == "held"]
        parts = []
        sb = t.get("stopped_by", "Not stated")
        if stopped_by_chance(t):
            parts.append(f"<b class='flag'>Stopped by chance:</b> {esc(sb if sb != 'Not stated' else 'not by a planned barrier')} "
                         f"<q>{esc(next((b.get('evidence', '') for b in held if b.get('barrier') == sb), ''))}</q>")
        elif sb != "Not stated":
            parts.append(f"<b>Stopped by:</b> {esc(sb)} (planned barrier)")
        for bi in w.get("binfo", []):
            if bi["k"] is None:
                parts.append(f"<b>{esc(bi['status'].capitalize())}:</b> {esc(bi['barrier'])} - the accident data has no tag for this barrier, so it cannot be traced there.")
                continue
            ex = ", ".join(f"<a href='{esc(u)}'>{esc(i)}</a>" + (f" ({d} dead)" if d else "") for i, u, d in bi["examples"])
            parts.append(f"<b>{esc(bi['status'].capitalize())}:</b> {esc(bi['barrier'])} - this barrier also failed in "
                         f"<b>{bi['k']} of {bi['n']}</b> '{esc(t['scenario'])}' accidents" + (f" (e.g. {ex})" if ex else "") + ".")
        if not parts:
            return ""
        return "<div class=barriers>" + "<br>".join(parts) + "</div>"

    # repeats (earlier warnings in waiting) -------------------------------------
    def norm_asset(s):
        return re.sub(r"[\s_]+", "-", str(s or "").strip().upper())
    groups = defaultdict(list)
    for t in tags:
        a_ = norm_asset(t.get("asset"))
        if a_ and a_ not in ("", "-", "NOT-STATED", "UNKNOWN"):
            groups[a_].append(t)
    repeats = sorted([(k, v) for k, v in groups.items() if len(v) >= 2], key=lambda kv: -len(kv[1]))
    said_before = [t for t in tags if t.get("repeat_mentioned")]

    # distributions --------------------------------------------------------
    sc_site = Counter(t["scenario"] for t in tags)
    sc_eu, sc_us = Counter(r["scenario"] for r in eu), Counter(r["scenario"] for r in us)
    ph_site = Counter(t["phase"] for t in tags)
    ph_eu, ph_us = Counter(r["phase"] for r in eu), Counter(r["phase"] for r in us)
    eq_site = Counter(e for t in tags for e in t["equipment"])
    eq_eu, eq_us = Counter(e for r in eu for e in r["equipment"]), Counter(e for r in us for e in r["equipment"])
    ca_site = Counter(c for t in tags for c in t.get("causes", []))
    ca_eu, ca_us = Counter(c for r in eu for c in r["root_causes"]), Counter(c for r in us for c in r["root_causes"])
    tier = Counter(t["pse_tier"] for t in tags)
    rtype = Counter(t["record_type"] for t in tags)
    conf = Counter(t["confidence"] for t in tags)
    lopc = sum(1 for t in tags if t["loss_of_containment"] == "Yes")
    nonroutine = {"Startup", "Shutdown", "Maintenance / repair", "Hot work", "Cleaning / decontamination",
                  "Commissioning / first run", "Upset / troubleshooting"}
    nr_site = sum(1 for t in tags if t["phase"] in nonroutine)
    nr_comp = sum(1 for r in comp if r["phase"] in nonroutine)

    # silent patterns: deadly elsewhere, absent here
    silent = []
    for s in vocab["scenario"]:
        k, nn = scen_fatal[s]
        if s == "Other or unclear" or nn < 10:
            continue
        if s == "Explosives or ammonium nitrate" and not any("Explosives" in t.get("hazards", []) for t in tags):
            continue  # only relevant to sites that handle explosives or ammonium nitrate
        if sc_site.get(s, 0) == 0 and k / nn >= 0.3:
            silent.append((s, k, nn))
    silent.sort(key=lambda x: -x[1] / x[2])

    tier12 = [t for t in tags if t["pse_tier"].startswith("Tier 1/2")]
    catastrophic = [t for t in tags if t.get("potential_severity", "").startswith(("Catastrophic", "Major"))]

    # ---------------------------------------------------------------- HTML
    site = a.site or "your site"
    H = [f"<!doctype html><html><head><meta charset='utf-8'><title>Near-miss lessons report - {esc(site)}</title><style>{CSS}</style></head><body>"]
    H.append(f"<h1>Your near misses vs. {len(comp)} serious chemical accidents</h1>")
    H.append(f"<p class=sub>{esc(site)} · {n} reports tagged · generated {dt.date.today().isoformat()} with process-safety-lessons · statistics: 645 EU major accidents (eMARS 1998-2025) + 122 CSB investigations · precedents from all {len(rows)} records ({min(int(r['year']) for r in rows if str(r['year']).isdigit())}-{max(int(r['year']) for r in rows if str(r['year']).isdigit())})</p>")
    H.append("<div class='box warn'><b>How to read this.</b> Your reports are mostly small events; the comparison set is serious accidents. "
             "The point is not to compare rates but to find which of your small events follow the same pattern as accidents that killed people elsewhere. "
             "Tags were made by AI from the report text and every tag is backed by a quote; a competent person must review the watchlist before acting on it. "
             "Percentages are only shown when based on 5 or more cases.</div>")
    H.append("<div class=box>"
             f"<span class=kpi><b>{n}</b>reports tagged</span>"
             f"<span class=kpi><b>{lopc}</b>with loss of containment</span>"
             f"<span class=kpi><b>{len(tier12)}</b>possible Tier 1/2 events to verify</span>"
             f"<span class=kpi><b>{sum(1 for t in tags if stopped_by_chance(t))}</b>stopped by chance, not by design</span>"
             f"<span class=kpi><b>{len(catastrophic)}</b>with major or catastrophic potential</span>"
             f"<span class=kpi><b>{len(repeats)}</b>{'asset' if len(repeats) == 1 else 'assets'} with repeat reports</span></div>")
    if a.findings and os.path.exists(a.findings):
        H.append("<h2>Key findings</h2><div class=box>" + md_to_html(open(a.findings, encoding="utf-8").read()) + "</div>")

    if tier12:
        H.append("<h2>1. Verify first: possible Tier 1/2 process safety events</h2>")
        H.append("<p class=small>API RP 754 / IOGP 456 class a loss of containment as Tier 1 or 2 by released quantity, injuries or fire. "
                 "The text rarely gives enough to decide, so these are flagged for a person to check against the thresholds. They may need external reporting.</p><table><tr><th>Report</th><th>Summary</th><th>Evidence</th></tr>")
        for t in tier12:
            H.append(f"<tr><td>{esc(t['id'])}</td><td>{esc(t.get('summary', ''))}</td><td><q>{esc((t.get('evidence') or {}).get('loss_of_containment', ''))}</q></td></tr>")
        H.append("</table>")

    H.append("<h2>2. Watchlist: your reports that match deadly accident patterns</h2>")
    H.append(f"<p class=small>On the watchlist: possible Tier 1/2 events, events stopped only by chance, reports with major or catastrophic potential, and reports whose accident pattern killed someone in at least {WATCH_SHARE}% of cases. Each report is matched to accident patterns (its scenario, alone and combined with its equipment or detail tags) that have at least 5 cases in the data; the pattern with the highest share of deaths is shown, with the scenario-wide figure for context. Order: possible Tier 1/2 events first, then events stopped by chance, then potential severity, then that share. Three closest precedents are linked for each.</p>")
    for w in watch[: a.watch]:
        t, bp = w["t"], w["bp"]
        crit = " crit" if bp["share"] >= 30 else ""
        H.append(f"<div class='box{crit}'><b>{esc(t['id'])}</b> · {esc(t.get('date', '') or rec.get(t['id'], {}).get('date', ''))} · "
                 f"<span class=tag>{esc(t['record_type'])}</span><span class=tag>{esc(t['pse_tier'])}</span><span class=tag>potential: {esc(t.get('potential_severity', ''))}</span><br>"
                 f"{esc(t.get('summary', ''))}<br><span class=small>Evidence: <q>{esc((t.get('evidence') or {}).get('scenario', ''))}</q></span>"
                 f"<p><b>Matching accident pattern:</b> {esc(bp['pattern'])} - someone died in <b>{bp['with_deaths']} of {bp['n']}</b> of these accidents"
                 + (f" (all '{esc(t['scenario'])}' accidents: {bp['scenario_with_deaths']} of {bp['scenario_n']})" if bp['pattern'] != t['scenario'] else "")
                 + ".</p>" + barrier_html(w) +
                 "<table><tr><th>Precedent</th><th>What happened</th><th>Deaths</th></tr>")
        for p in w["prec"]:
            H.append(f"<tr><td><a href='{esc(p['url'])}'>{esc(p['id'])}</a><br><span class=small>{esc(p['source'])} {esc(p['year'])}</span></td>"
                     f"<td>{esc(p['title'])}<br><span class=small>{esc(p['what_happened'] or p['lesson'])}</span></td><td class=n>{esc(p['deaths'])}</td></tr>")
        H.append("</table></div>")
    if len(watch) > a.watch:
        H.append(f"<p class=small>{len(watch) - a.watch} more watchlist reports are in tagged-reports.csv (column watchlist = yes).</p>")
    if not watch:
        H.append("<p>No report met the watchlist criteria.</p>")
    if other_matched:
        H.append("<h3>Other reports that match an accident pattern</h3><p class=small>Lower potential and patterns where deaths were less common. Precedents are in tagged-reports.csv.</p>"
                 "<table><tr><th>Report</th><th>Summary</th><th>Pattern</th><th>Accidents with a death</th></tr>")
        for w in other_matched:
            H.append(f"<tr><td>{esc(w['t']['id'])}</td><td>{esc(w['t'].get('summary', ''))}</td><td>{esc(w['bp']['pattern'])}</td>"
                     f"<td class=n>{w['bp']['with_deaths']} of {w['bp']['n']}</td></tr>")
        H.append("</table>")

    if unmatched:
        H.append("<h3>High potential, no matching accident pattern</h3><p class=small>These reports were tagged with major or catastrophic potential, or as possible Tier 1/2, but do not fit one of the 15 accident patterns, so the data cannot add precedents. They still need review.</p><table><tr><th>Report</th><th>Summary</th><th>Tier / potential</th></tr>")
        for t in unmatched:
            H.append(f"<tr><td>{esc(t['id'])}</td><td>{esc(t.get('summary', ''))}</td><td>{esc(t['pse_tier'])}<br>{esc(t.get('potential_severity', ''))}</td></tr>")
        H.append("</table>")

    H.append("<h2>3. Barrier analysis</h2>")
    H.append("<p class=small>A near miss is an accident where at least one barrier held. For each report, the tagger recorded which barriers held, "
             "failed, were missing or were bypassed, each backed by a quote. The accident column shows how often the same barrier type failed in the "
             "767 accidents (derived from their root-cause and detail tags, so it undercounts barriers the reports do not name).</p>")
    chance = [t for t in tags if stopped_by_chance(t)]
    if chance:
        H.append("<div class='box crit'><b>Stopped by chance, not by design.</b> In these reports no planned barrier stopped the event; "
                 "someone happened to notice, or the conditions happened to be right. The next time, that may not happen.<ul>")
        for t in chance:
            ev = next((b.get("evidence", "") for b in (t.get("barriers") or []) if b.get("barrier") == t.get("stopped_by")), "")
            H.append(f"<li><b>{esc(t['id'])}</b>: {esc(t.get('summary', ''))} <span class=small><q>{esc(ev)}</q></span></li>")
        H.append("</ul></div>")
    bcount = defaultdict(lambda: Counter())
    for t in tags:
        for b in t.get("barriers") or []:
            if b.get("barrier") != CHANCE:
                bcount[b["barrier"]]["held" if b["status"] == "held" else "weak"] += 1
    acc_b = Counter(b for r in comp for b in accident_barriers(r))
    if bcount:
        H.append("<table><tr><th>Barrier</th><th>Failed, missing or bypassed in your reports</th><th>Held in your reports</th><th>Failed in the accidents (n=767)</th></tr>")
        for bname, c in sorted(bcount.items(), key=lambda kv: (-kv[1]["weak"], kv[0])):
            accc = f"{acc_b.get(bname, 0)} of {len(comp)}" if bname in DERIVABLE else "not in the accident tags"
            H.append(f"<tr><td>{esc(bname)}</td><td class=n>{c['weak']}</td><td class=n>{c['held']}</td><td class=n>{accc}</td></tr>")
        H.append("</table>")

    H.append("<h2>4. Earlier warnings in waiting</h2>")
    H.append("<p class=small>In the US data, 41 of 122 CSB investigations (34%) found earlier warnings nobody acted on; those accidents killed 78 people. Repeat reports on the same equipment are the warnings to act on now.</p>")
    if repeats:
        H.append("<table><tr><th>Asset / location</th><th>Reports</th><th>Scenarios</th><th>IDs</th></tr>")
        for k, v in repeats:
            H.append(f"<tr><td><b>{esc(k)}</b></td><td class=n>{len(v)}</td><td>{esc('; '.join(sorted({x['scenario'] for x in v})))}</td><td>{esc(', '.join(x['id'] for x in v))}</td></tr>")
        H.append("</table>")
    else:
        H.append("<p>No asset or tag number appears in two or more reports. (This needs the asset to be named in the report.)</p>")
    if said_before:
        H.append("<h3>Reports that say it happened before</h3><table><tr><th>Report</th><th>Evidence</th></tr>")
        for t in said_before:
            H.append(f"<tr><td>{esc(t['id'])}</td><td><q>{esc((t.get('evidence') or {}).get('repeat_mentioned', ''))}</q></td></tr>")
        H.append("</table>")

    H.append("<h2>5. Your profile next to the accident data</h2>")
    H.append(f"<p>Outside normal operation (startup, shutdown, maintenance, hot work, cleaning, commissioning, upsets): "
             f"<b>{pct(nr_site, n)}</b> of your reports vs <b>{pct(nr_comp, len(comp))}</b> of the accidents.</p>")
    H.append("<h3>Accident pattern (scenario)</h3>")
    H.append(compare_table("Scenario", sc_site, n, sc_eu, sc_us, vocab["scenario"], fatal_txt))
    if silent:
        H.append("<div class='box warn'><b>Deadly elsewhere, absent from your reports.</b> These patterns killed someone in 30% or more of accidents but appear in none of your reports. "
                 "Either they are well controlled, or the jobs that create them are not being reported as near misses. Worth asking which.<ul>")
        for s, k, nn in silent:
            H.append(f"<li>{esc(s)}: deaths in {round(100 * k / nn)}% ({k} of {nn})</li>")
        H.append("</ul></div>")
    H.append("<h3>Job phase</h3>")
    H.append(compare_table("Phase", ph_site, n, ph_eu, ph_us, vocab["phase"]))
    H.append("<h3>Equipment</h3>")
    H.append(compare_table("Equipment", eq_site, n, eq_eu, eq_us, vocab["equipment"]))
    if ca_site:
        H.append("<h3>Causes named in the reports</h3><p class=small>Near-miss reports usually name fewer causes than investigations; read low shares as 'not written down', not 'not present'.</p>")
        H.append(compare_table("Cause", ca_site, n, ca_eu, ca_us, vocab["causes"]))

    det_site = defaultdict(Counter)
    for t in tags:
        for k, v in (t.get("detail") or {}).items():
            for vv in (v if isinstance(v, list) else [v]):
                det_site[k][vv] += 1
    if det_site:
        H.append("<h3>Where and how (detail tags)</h3><table><tr><th>Detail</th><th>Your reports</th><th>EU accidents with this detail</th></tr>")
        for k in DETAIL_KEYS:
            if k not in det_site:
                continue
            base = Counter(v for r in rows if r.get(k) for v in (split_multi(r[k]) if k == "overfill_barriers_failed" else [r[k]]))
            nb = sum(1 for r in rows if r.get(k))
            for v, c in det_site[k].most_common():
                H.append(f"<tr><td>{esc(k.replace('_', ' '))}: {esc(v)}</td><td class=n>{c}</td><td class=n>{pct(base.get(v, 0), nb)}</td></tr>")
        H.append("</table>")

    H.append("<h2>6. Classification summary</h2><table><tr><th>Process safety tier (API RP 754 / IOGP 456)</th><th>Reports</th></tr>")
    for k in vocab["site_only"]["pse_tier"]:
        if tier.get(k):
            H.append(f"<tr><td>{esc(k)}</td><td class=n>{tier[k]}</td></tr>")
    H.append("</table><table><tr><th>Record type</th><th>Reports</th></tr>")
    for k, v in rtype.most_common():
        H.append(f"<tr><td>{esc(k)}</td><td class=n>{v}</td></tr>")
    H.append("</table>")

    H.append("<h2>7. Data quality</h2><div class=box>")
    H.append(f"<p>Tag confidence: high {conf.get('high', 0)}, medium {conf.get('medium', 0)}, low {conf.get('low', 0)}. "
             f"Reports that fit none of the 15 accident patterns ('Other or unclear', e.g. occupational events or vague texts): {sc_site.get('Other or unclear', 0)}.</p>")
    ir = os.path.join(os.path.dirname(a.records), "ingest_report.json")
    if os.path.exists(ir):
        j = json.load(open(ir, encoding="utf-8"))
        H.append(f"<p>Input: {j['records']} records; median {j['words_median']} words per report. Issues found on reading: {esc('; '.join(f'{v} x {k}' for k, v in j['issues'].items()) or 'none')}. "
                 f"Duplicates skipped: {len(j.get('duplicates', []))}.</p>")
    if warns:
        H.append("<p>Validator adjustments: " + esc("; ".join(warns[:10])) + "</p>")
    H.append("</div>")

    H.append("<h2>Method and limits</h2><div class='box small'>"
             "<p><b>Comparison data.</b> 645 EU major accidents (eMARS, 1998-2025) and 122 US Chemical Safety Board investigations, tagged with the same categories; "
             "1,376 records in total including other eMARS events, used for precedent search. European reports are shorter and name fewer causes (2.2 vs 4.0 per accident), so European cause shares are minimums. "
             "Detail tags (leak point, isolation gap, overfill barrier, hot work) exist for 233 European reports, about two thirds low confidence.</p>"
             "<p><b>Your tags.</b> Made by AI from the text of each report, using fixed lists. Every scenario and detail tag is backed by a quote that was checked word-for-word against the report by script. "
             "Process safety tiers follow API RP 754 (3rd ed.) and IOGP Report 456 definitions, but Tier 1/2 needs release quantities that reports rarely give, so possible Tier 1/2 events are flagged for verification, never confirmed.</p>"
             "<p><b>What this is not.</b> Not a risk assessment, not a prediction, and not a substitute for investigation, HAZOP or LOPA. The share of accidents with a death describes what happened elsewhere, not the probability at your site.</p>"
             "<p>Data: eMARS (&copy; European Union) and the U.S. Chemical Safety Board. Not affiliated with either.</p></div>")
    H.append("</body></html>")
    with open(os.path.join(a.out, "report.html"), "w", encoding="utf-8") as f:
        f.write("\n".join(H))

    # tagged CSV for the user's own system -------------------------------------
    wl = {w["t"]["id"]: w for w in watch + other_matched}
    on_watch = {w["t"]["id"] for w in watch}
    cols = ["id", "date", "asset", "area", "summary", "record_type", "pse_tier", "loss_of_containment", "potential_severity",
            "phase", "scenario", "equipment", "hazards", "potential_events", "causes"] + DETAIL_KEYS + \
           ["keywords", "stopped_by", "stopped_by_design", "barriers", "repeat_mentioned", "confidence", "watchlist", "pattern_with_deaths", "top_precedents", "evidence", "site_code", "notes", "source"]
    with open(os.path.join(a.out, "tagged-reports.csv"), "w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(cols)
        for t in tags:
            d = t.get("detail") or {}
            w = wl.get(t["id"])
            row = [t["id"], iso_date(t.get("date") or rec[t["id"]].get("date", "")), t.get("asset", ""), t.get("area", ""), t.get("summary", ""),
                   t["record_type"], t["pse_tier"], t["loss_of_containment"], t.get("potential_severity", ""), t["phase"], t["scenario"],
                   "; ".join(t["equipment"]), "; ".join(t.get("hazards", [])), "; ".join(t.get("potential_events", [])), "; ".join(t.get("causes", []))]
            row += ["; ".join(d[k]) if isinstance(d.get(k), list) else d.get(k, "") for k in DETAIL_KEYS]
            row += ["; ".join(t.get("keywords", [])), t.get("stopped_by", ""), t.get("stopped_by_design", ""),
                    "; ".join(f"{b.get('barrier')}: {b.get('status')}" for b in t.get("barriers") or []),
                    t.get("repeat_mentioned", False), t["confidence"],
                    "yes" if t["id"] in on_watch or t in unmatched or t["pse_tier"].startswith("Tier 1/2") else "",
                    f"{w['bp']['pattern']}: deaths in {w['bp']['with_deaths']} of {w['bp']['n']} accidents" if w else "",
                    " | ".join(f"{p['id']} {p['url']}" for p in w["prec"]) if w else "",
                    json.dumps(t.get("evidence") or {}, ensure_ascii=False), t.get("site_code", ""), t.get("notes", ""), rec[t["id"]].get("source", "")]
            wr.writerow(row)
        for r in records:  # duplicates are listed, not silently dropped
            if r.get("duplicate_of"):
                wr.writerow([r["id"]] + [""] * (len(cols) - 3) + [f"duplicate of {r['duplicate_of']} - not tagged", r.get("source", "")])

    summary = {"n": n, "loss_of_containment": lopc, "tier_1_2_to_verify": [t["id"] for t in tier12],
               "major_or_catastrophic_potential": [t["id"] for t in catastrophic],
               "non_routine": pct(nr_site, n), "non_routine_accidents": pct(nr_comp, len(comp)),
               "scenarios": dict(sc_site.most_common()), "silent_deadly_patterns": [f"{s}: deaths in {k} of {nn}" for s, k, nn in silent],
               "high_potential_no_pattern": [t["id"] for t in unmatched],
               "other_matched": [w["t"]["id"] for w in other_matched],
               "watchlist_top": [{"id": w["t"]["id"], "pattern": w["bp"]["pattern"], "deaths_share": f"{w['bp']['with_deaths']} of {w['bp']['n']}",
                                  "precedents": [p["id"] for p in w["prec"]]} for w in watch[:10]],
               "stopped_by_chance": [t["id"] for t in tags if stopped_by_chance(t)],
               "barriers_not_held": dict(Counter(b["barrier"] for t in tags for b in not_held(t)).most_common()),
               "repeat_assets": {k: [x["id"] for x in v] for k, v in repeats}, "confidence": dict(conf),
               "validator_warnings": warns}
    json.dump(summary, open(os.path.join(a.out, "summary.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"Wrote {os.path.join(a.out, 'report.html')}, tagged-reports.csv and summary.json")
    print(f"Watchlist {len(watch)}, other matches {len(other_matched)}, high potential without pattern {len(unmatched)}, "
          f"possible Tier 1/2 {len(tier12)}, repeat assets {len(repeats)}. Details in summary.json.")


# ----------------------------------------------------------------------------- backtest
def cmd_backtest(a):
    """Blind backtest on earlier warnings documented by the CSB.

    Inputs: records (the warning texts, written as near-miss reports), tags (made blind, without knowing the accident),
    key (warning id -> accident id, with the CSB quote it came from) and final (barriers that failed in each accident,
    tagged from the CSB report). Measures whether the tool would have flagged each warning, whether it pointed to the
    accident type that followed, and whether the barrier that failed in the warning failed again in the accident.
    A permutation test (warnings re-paired with random other accidents) gives the agreement expected by chance."""
    import random
    vocab = load_vocab()
    rows = load_accidents()
    by_id = {r["id"]: r for r in rows}
    comp = comparison_set(rows)
    records = load_jsonl(a.records)
    tags = {t["id"]: t for t in load_jsonl(a.tags)}
    key = {k["id"]: k for k in load_jsonl(a.key)}
    # "Follow-up of earlier warnings" is left out of the barrier comparison: every accident in this set had earlier
    # warnings by selection, so matching on it would be circular.
    CIRC = "Follow-up of earlier warnings"
    final = {f["accident_id"]: {b["barrier"] for b in f.get("barriers_failed", []) if b["barrier"] != CIRC} for f in load_jsonl(a.final)}
    errs, warns = validate_tags(list(tags.values()), records, vocab)
    if errs:
        for e in errs[:20]:
            print("ERROR", e)
        sys.exit("Backtest tags are not valid.")
    allb = set(all_barriers(vocab))
    for acc, bs in final.items():
        bad = bs - allb
        if bad:
            sys.exit(f"final barriers for {acc} not in vocabulary: {bad}")

    def pattern_share(t, exclude):
        """Highest share of deaths among patterns matching this warning (n >= MIN_N), excluding the accident it preceded."""
        pool = [r for r in comp if r["id"] != exclude and r["scenario"] == t["scenario"]]
        cands = [pool] + [[r for r in pool if e in r["equipment"]] for e in t["equipment"]]
        best = 0.0
        for sel in cands:
            if len(sel) >= MIN_N:
                best = max(best, sum(1 for r in sel if (r["deaths"] or 0) > 0) / len(sel))
        return best

    def high_pot(t):
        return t["pse_tier"].startswith("Tier 1/2") or t.get("potential_severity", "").startswith(("Catastrophic", "Major"))

    cases = []
    for wid, k in key.items():
        t = tags.get(wid)
        acc = by_id.get(k["accident_id"])
        if not t or not acc:
            continue
        nh = {b["barrier"] for b in not_held(t)} - {CIRC}
        share = pattern_share(t, acc["id"]) if t["scenario"] != "Other or unclear" else 0.0
        flagged = high_pot(t) or stopped_by_chance(t) or share >= 0.25
        fb = final.get(acc["id"], set())
        cases.append({"warning": wid, "accident": acc["id"], "accident_title": acc["title"], "year": acc["year"], "deaths": acc["deaths"],
                      "url": acc["source_url"], "warning_summary": t.get("summary", ""), "csb_quote": k.get("csb_quote", ""),
                      "warning_scenario": t["scenario"], "accident_scenario": acc["scenario"],
                      "scenario_match": t["scenario"] == acc["scenario"], "flagged": flagged,
                      "why_flagged": "; ".join(x for x, c in [("possible Tier 1/2", t["pse_tier"].startswith("Tier 1/2")),
                                                              ("major/catastrophic potential", t.get("potential_severity", "").startswith(("Catastrophic", "Major"))),
                                                              ("stopped by chance", stopped_by_chance(t)),
                                                              (f"pattern deadly in {round(100 * share)}% of accidents", share >= 0.25)] if c),
                      "warning_barriers_not_held": sorted(nh), "accident_barriers_failed": sorted(fb),
                      "same_barrier": sorted(nh & fb), "barrier_match": bool(nh & fb),
                      "stopped_by_chance": stopped_by_chance(t), "derived_barriers": sorted(accident_barriers(acc) - {CIRC})})
    if not cases:
        sys.exit("No warning could be paired with its accident.")
    n = len(cases)
    accs = sorted({c["accident"] for c in cases})

    # permutation baseline: pair each warning with a random accident from the set (excluding its own)
    rnd = random.Random(42)
    scen_of = {c["accident"]: c["accident_scenario"] for c in cases}
    obs_s = sum(c["scenario_match"] for c in cases)
    obs_b = sum(c["barrier_match"] for c in cases)
    perm_s, perm_b = [], []
    for _ in range(a.permutations):
        ss = bb = 0
        for c in cases:
            other = rnd.choice([x for x in accs if x != c["accident"]] or accs)
            ss += c["warning_scenario"] == scen_of[other]
            bb += bool(set(c["warning_barriers_not_held"]) & final.get(other, set()))
        perm_s.append(ss)
        perm_b.append(bb)
    # accident-level: how many accidents have at least one warning sharing a failed barrier, observed vs by chance
    by_acc = defaultdict(list)
    for c in cases:
        by_acc[c["accident"]].append(set(c["warning_barriers_not_held"]))
    obs_a = sum(1 for acc_, ws in by_acc.items() if any(w & final.get(acc_, set()) for w in ws))
    perm_a = []
    for _ in range(a.permutations):
        shuffled = accs[:]
        rnd.shuffle(shuffled)
        perm_a.append(sum(1 for acc_, other in zip(accs, shuffled) if any(w & final.get(other, set()) for w in by_acc[acc_])))
    p_a = (1 + sum(1 for x in perm_a if x >= obs_a)) / (1 + len(perm_a))
    p_s = (1 + sum(1 for x in perm_s if x >= obs_s)) / (1 + len(perm_s))
    p_b = (1 + sum(1 for x in perm_b if x >= obs_b)) / (1 + len(perm_b))

    # how well do the coarse derived barriers (from tags) agree with barriers read from the full CSB reports?
    tp = sum(len(set(c["derived_barriers"]) & set(c["accident_barriers_failed"])) for c in {c["accident"]: c for c in cases}.values())
    nd = sum(len(c["derived_barriers"]) for c in {c["accident"]: c for c in cases}.values())
    nr = sum(len(c["accident_barriers_failed"]) for c in {c["accident"]: c for c in cases}.values())

    res = {"warnings": n, "accidents": len(accs), "deaths_in_these_accidents": sum((by_id[x]["deaths"] or 0) for x in accs),
           "flagged": f"{sum(c['flagged'] for c in cases)} of {n}",
           "accidents_with_at_least_one_flagged_warning": f"{len({c['accident'] for c in cases if c['flagged']})} of {len(accs)}",
           "stopped_by_chance": f"{sum(c['stopped_by_chance'] for c in cases)} of {n}",
           "scenario_match": f"{obs_s} of {n}", "scenario_match_by_chance_mean": round(sum(perm_s) / len(perm_s), 1), "scenario_p_value": round(p_s, 4),
           "barrier_match": f"{obs_b} of {n}", "barrier_match_by_chance_mean": round(sum(perm_b) / len(perm_b), 1), "barrier_p_value": round(p_b, 4),
           "accidents_where_a_warning_showed_the_barrier_that_later_failed": f"{obs_a} of {len(accs)}",
           "accidents_barrier_match_by_chance_mean": round(sum(perm_a) / len(perm_a), 1), "accidents_barrier_p_value": round(p_a, 4),
           "same_barrier_counts": dict(Counter(b for c in cases for b in c["same_barrier"]).most_common()),
           "derived_vs_report_barriers": {"derived": nd, "from_reports": nr, "agree": tp,
                                          "precision": f"{tp} of {nd}", "recall": f"{tp} of {nr}"},
           "permutations": a.permutations, "validator_warnings": len(warns)}
    os.makedirs(a.out, exist_ok=True)
    json.dump({"results": res, "cases": cases}, open(os.path.join(a.out, "backtest.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(os.path.join(a.out, "backtest-cases.csv"), "w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        cols = ["warning", "accident", "accident_title", "year", "deaths", "warning_summary", "csb_quote", "flagged", "why_flagged",
                "warning_scenario", "accident_scenario", "scenario_match", "warning_barriers_not_held", "accident_barriers_failed", "same_barrier", "url"]
        wr.writerow(cols)
        for c in cases:
            wr.writerow(["; ".join(c[k]) if isinstance(c[k], list) else c[k] for k in cols])

    # page ---------------------------------------------------------------------------------------
    H = [f"<!doctype html><html><head><meta charset='utf-8'><title>Backtest on CSB earlier warnings</title><style>{CSS}</style></head><body>"]
    H.append("<h1>Would it have flagged the warnings?</h1>")
    H.append(f"<p class=sub>Blind backtest on earlier warnings documented in {len(accs)} U.S. Chemical Safety Board investigations "
             f"({res['deaths_in_these_accidents']} deaths). Generated {dt.date.today().isoformat()} with process-safety-lessons.</p>")
    H.append("<div class='box warn'><b>Method.</b> The CSB found earlier warnings nobody acted on in 41 of 122 investigations. Each warning described in the "
             "full CSB final report was rewritten as a near-miss report of the time, without any mention of the later accident, and backed by a quote from the "
             "report. A separate tagger, who never saw the accident, tagged each warning with the same rules the skill uses on site reports. The accident "
             "itself was excluded from every statistic used to judge its own warning. The barriers that failed in each accident were tagged separately from the "
             "CSB report. A permutation test (each warning re-paired at random with another accident in the set, "
             f"{a.permutations:,} times) shows how much agreement chance alone would give. 'Follow-up of earlier warnings' is left out of the barrier comparison, "
             "because every accident in the set had earlier warnings by selection.</div>")
    H.append("<div class=box>"
             f"<span class=kpi><b>{res['flagged']}</b>warnings put on the watchlist</span>"
             f"<span class=kpi><b>{res['accidents_where_a_warning_showed_the_barrier_that_later_failed']}</b>accidents where a warning already showed a barrier that later failed (chance: {res['accidents_barrier_match_by_chance_mean']})</span>"
             f"<span class=kpi><b>{res['barrier_match']}</b>warnings showing a barrier that failed again in the accident (chance: {res['barrier_match_by_chance_mean']})</span>"
             f"<span class=kpi><b>{res['scenario_match']}</b>warnings pointing to the accident type that followed (chance: {res['scenario_match_by_chance_mean']})</span>"
             "</div>")
    H.append("<h2>What the numbers mean</h2><ul>"
             f"<li><b>Flagged:</b> the warning met the watchlist rule (possible Tier 1/2, major or catastrophic potential, stopped by chance, or a pattern in which someone died in at least 25% of accidents). "
             "This measures sensitivity only: without a full site log of ordinary near misses, it cannot say how many false alarms the rule raises.</li>"
             f"<li><b>Same barrier:</b> a barrier that failed, was missing or was bypassed in the warning was among the barriers that failed in the accident. "
             f"Observed {res['barrier_match']} vs {res['barrier_match_by_chance_mean']} expected by chance (one-sided p = {res['barrier_p_value']}).</li>"
             f"<li><b>Per accident:</b> {res['accidents_where_a_warning_showed_the_barrier_that_later_failed']} accidents had at least one warning showing a barrier that later failed, "
             f"against {res['accidents_barrier_match_by_chance_mean']} expected by chance (p = {res['accidents_barrier_p_value']}). The margin is small because a few barriers "
             "(hazard identification, procedures, inspection) fail in most accidents. The per-warning comparison above is the more informative one.</li>"
             f"<li><b>Same accident type:</b> the warning's scenario equals the accident's. Observed {res['scenario_match']} vs {res['scenario_match_by_chance_mean']} by chance (p = {res['scenario_p_value']}).</li>"
             f"<li><b>Derived barriers check:</b> the skill derives the barriers that failed in all 767 accidents from their root-cause tags. Against barriers read from the full CSB reports, "
             f"{res['derived_vs_report_barriers']['precision']} derived barriers were confirmed and they cover {res['derived_vs_report_barriers']['recall']} of the report barriers. "
             "The derived counts are therefore minimums.</li></ul>")
    if res["same_barrier_counts"]:
        H.append("<h2>The barriers that failed twice</h2><table><tr><th>Barrier</th><th>Warnings where it failed and then failed again in the accident</th></tr>")
        for b, c in res["same_barrier_counts"].items():
            H.append(f"<tr><td>{esc(b)}</td><td class=n>{c}</td></tr>")
        H.append("</table>")
    H.append("<h2>Every case</h2><table><tr><th>Accident</th><th>The warning (as tagged blind)</th><th>Flagged?</th><th>Barrier that failed twice</th></tr>")
    for c in sorted(cases, key=lambda c: (c["accident"], c["warning"])):
        H.append(f"<tr><td><a href='{esc(c['url'])}'>{esc(c['accident_title'])}</a><br><span class=small>{esc(c['year'])} · {esc(c['deaths'])} dead</span></td>"
                 f"<td>{esc(c['warning_summary'])}<br><span class=small>CSB: <q>{esc(c['csb_quote'][:220])}</q></span></td>"
                 f"<td>{'yes' if c['flagged'] else 'no'}<br><span class=small>{esc(c['why_flagged'])}</span></td>"
                 f"<td>{esc('; '.join(c['same_barrier']) or '-')}</td></tr>")
    H.append("</table>")
    H.append("<h2>Limits</h2><div class='box small'><p>The warnings are the ones the CSB chose to document after the fact, so they are the clearest precursors, not a random sample of near misses. "
             "The rewritten warnings and both sets of tags were made by AI agents; the tagger was blind to the accident but used the same model family. "
             "Agreement with independent human experts has not been measured yet. Small numbers: read the counts, not percentages.</p></div></body></html>")
    open(os.path.join(a.out, "backtest.html"), "w", encoding="utf-8").write("\n".join(H))
    print(json.dumps(res, indent=1, ensure_ascii=False))


# ----------------------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("selfcheck").set_defaults(func=cmd_selfcheck)
    sp.add_parser("vocab").set_defaults(func=cmd_vocab)
    s = sp.add_parser("ingest"); s.add_argument("inputs", nargs="+"); s.add_argument("--out", required=True)
    s.add_argument("--text-cols", help="only use these columns, separated by ;"); s.add_argument("--id-col")
    s.add_argument("--one-per-file", action="store_true", help="do not split text files into several reports")
    s.set_defaults(func=cmd_ingest)
    s = sp.add_parser("skeleton"); s.add_argument("records"); s.add_argument("--out", required=True); s.set_defaults(func=cmd_skeleton)
    s = sp.add_parser("batches"); s.add_argument("records"); s.add_argument("--size", type=int, default=25); s.add_argument("--out", required=True); s.set_defaults(func=cmd_batches)
    s = sp.add_parser("merge"); s.add_argument("tags_dir"); s.add_argument("--out", required=True); s.set_defaults(func=cmd_merge)
    s = sp.add_parser("validate"); s.add_argument("tags"); s.add_argument("--records", required=True); s.set_defaults(func=cmd_validate)
    s = sp.add_parser("report"); s.add_argument("tags"); s.add_argument("--records", required=True); s.add_argument("--out", required=True)
    s.add_argument("--findings"); s.add_argument("--site"); s.add_argument("--watch", type=int, default=15)
    s.add_argument("--allow-invalid", action="store_true"); s.set_defaults(func=cmd_report)
    for name, fn in (("match", cmd_match), ("profile", cmd_profile)):
        s = sp.add_parser(name)
        s.add_argument("--scenario"); s.add_argument("--phase"); s.add_argument("--equipment")
        if name == "match":
            s.add_argument("--hazards"); s.add_argument("--keywords"); s.add_argument("--detail", action="append"); s.add_argument("--top", type=int, default=8)
        s.set_defaults(func=fn)
    s = sp.add_parser("backtest"); s.add_argument("--records", required=True); s.add_argument("--tags", required=True)
    s.add_argument("--key", required=True); s.add_argument("--final", required=True); s.add_argument("--out", required=True)
    s.add_argument("--permutations", type=int, default=10000); s.set_defaults(func=cmd_backtest)
    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
