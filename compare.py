#!/usr/bin/env python3
"""Compare two report.json files and write what was fixed / what is new.

usage: compare.py PREV_REPORT_JSON NEW_REPORT_JSON OUT_ZMENY_JSON
"""
import json
import sys


def occurrences(report):
    """One record per (broken link, page): {key, cat, cat_label, href, page, title}."""
    out = {}
    for r in report["rows"]:
        hrefs = r.get("images") or [r["href"]]
        for p in r["pages"]:
            for h in hrefs:
                key = f'{r["cat"]}|{h.strip()}|{p["url"]}'
                out[key] = {"cat": r["cat"], "cat_label": r["cat_label"], "href": h, "page": p["url"],
                            "title": p.get("title", ""), "priority": r["priority"]}
    return out


def compare(prev, new):
    a, b = occurrences(prev), occurrences(new)
    fixed = [a[k] for k in sorted(a) if k not in b]
    added = [b[k] for k in sorted(b) if k not in a]
    return {
        "prev_date": prev["summary"].get("date", "2026-11-22"),
        "date": new["summary"].get("date"),
        "prev_occurrences": len(a),
        "occurrences": len(b),
        "fixed": fixed,
        "new": added,
        "new_searched": not new["summary"].get("partial", False),
    }


if __name__ == "__main__":
    prev = json.load(open(sys.argv[1]))
    new = json.load(open(sys.argv[2]))
    z = compare(prev, new)
    json.dump(z, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
    print(f"opraveno: {len(z['fixed'])}, nové: {len(z['new'])}, zbývá: {z['occurrences']} (předtím {z['prev_occurrences']})")
