#!/usr/bin/env python3
"""Drop occurrences that recheck.py found fixed from report.json (a partial update without a full crawl).

usage: apply_recheck.py REPORT_DIR RECHECK_JSON
Writes REPORT_DIR/report.json (remaining problems) and keeps the previous one as REPORT_DIR/report.prev.json.
"""
import json
import shutil
import sys
from collections import defaultdict

REP, RC = sys.argv[1], sys.argv[2]
rep = json.load(open(f"{REP}/report.json"))
rc = json.load(open(RC))
shutil.copy(f"{REP}/report.json", f"{REP}/report.prev.json")

broken = defaultdict(set)  # row index -> {(page, href)}
for r in rc["results"]:
    if r["state"] == "still_broken":
        broken[r["row"]].add((r["page"], r["href"]))

rows = []
for i, r in enumerate(rep["rows"]):
    keep = broken.get(i, set())
    if not keep:
        continue
    pages_left = {p for p, _ in keep}
    r = dict(r)
    r["pages"] = [p for p in r["pages"] if p["url"] in pages_left]
    if r.get("images"):
        r["images"] = [h for h in r["images"] if any(h == k[1] for k in keep)]
        r["href"] = (f"Obrázky ze starého webu ({len(r['images'])} ks), např. {r['images'][0]}"
                     if len(r["images"]) > 1 else r["images"][0])
    r["n_pages"] = len(r["pages"])
    rows.append(r)

s = dict(rep["summary"])
s["date"] = rc["date"]
s["partial"] = True
s["total"] = len(rows)
s["pages_affected"] = len({p["url"] for r in rows for p in r["pages"]})
s["occurrences"] = sum(r["n_pages"] for r in rows)
cats = defaultdict(int)
for r in rows:
    cats[r["cat"]] += 1
s["by_cat"] = cats
rep.update(summary=s, rows=rows)
json.dump(rep, open(f"{REP}/report.json", "w"), ensure_ascii=False)
print(f"zbývá {len(rows)} chybných odkazů na {s['pages_affected']} stránkách")
