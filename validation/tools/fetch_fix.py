import os, sys, time, urllib.request
raw = sys.argv[1]
FIX = {"C3631": "6339", "C3494": "5917", "C3543": "5591", "C3605": "6220", "C3500": "5671"}
for cid, doc in FIX.items():
    for attempt in range(4):
        try:
            req = urllib.request.Request(f"https://www.csb.gov/file.aspx?DocumentId={doc}", headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=120).read()
            if not data.startswith(b"%PDF"):
                raise ValueError("not a pdf")
            open(os.path.join(raw, f"{cid}.pdf"), "wb").write(data)
            print(cid, "ok", len(data))
            break
        except Exception as e:
            print(cid, "attempt", attempt + 1, e)
            time.sleep(5)
