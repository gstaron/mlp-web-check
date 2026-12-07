#!/usr/bin/env python3
"""Print a short status summary (Slovak) from report/report.json and report/zmeny.json."""
import json
import os
import sys
from collections import Counter

REP = sys.argv[1] if len(sys.argv) > 1 else "report"
rep = json.load(open(f"{REP}/report.json"))
s = rep["summary"]
z = json.load(open(f"{REP}/zmeny.json")) if os.path.exists(f"{REP}/zmeny.json") else None
pri = Counter(r["priority"] for r in rep["rows"])

lines = [f"mlp.cz {s['date']}: zostáva {s['total']} chybných odkazov na {s['pages_affected']} stránkach "
         f"(priorita 1: {pri.get(1, 0)}, 2: {pri.get(2, 0)}, 3: {pri.get(3, 0)})."]
if z:
    lines.append(f"Od {z['prev_date']}: opravené {len(z['fixed'])} výskytov, nové {len(z['new'])}, "
                 f"spolu výskytov {z['occurrences']} (predtým {z['prev_occurrences']}).")
    if z["fixed"]:
        by = Counter(f["cat_label"] for f in z["fixed"]).most_common(3)
        lines.append("Opravené: " + ", ".join(f"{k} ({v})" for k, v in by) + ".")
    if z["new"]:
        by = Counter(f["cat_label"] for f in z["new"]).most_common(3)
        lines.append("Nové: " + ", ".join(f"{k} ({v})" for k, v in by) + ".")
summary = "\n".join(lines)
open(f"{REP}/summary.txt", "w").write(summary + "\n")
print(summary)
