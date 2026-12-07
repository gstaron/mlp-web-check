#!/usr/bin/env python3
"""Re-check every finding from report/report.json against the live site.

For each affected page: is the broken link still on the page? If yes, does its target work now?
Output: data/recheck-<date>.json
"""
import json
import os
import sys
import time
from collections import defaultdict
from datetime import date
from urllib.parse import urlsplit

import requests

from crawler import polite_get, extract, check, normalize, INTERNAL_HOSTS

D = sys.argv[1] if len(sys.argv) > 1 else "data"
REP = sys.argv[2] if len(sys.argv) > 2 else "report"
OUT = f"{D}/recheck-{date.today().isoformat()}.json"

rows = json.load(open(f"{REP}/report.json"))["rows"]
findings = json.load(open(f"{D}/findings.json"))["findings"]

# original raw hrefs per (page, row) -- the language-switch row lost its raw href while grouping
lang_raw = {f["page"]: f["href"] for f in findings
            if f["region"] == "layout" and f["text"] in ("EN", "CZ", "CS") and f["status"] == 404}
image_raw = defaultdict(list)
for r in rows:
    if r["cat"] == "image":
        image_raw[r["page"]] = r.get("images") or [r["href"]]

todo = defaultdict(list)  # page -> [(row_index, raw)]
for i, r in enumerate(rows):
    for p in r["pages"]:
        if r["cat"] == "lang_switch":
            raws = [lang_raw.get(p["url"])]
        elif r["cat"] == "image":
            raws = image_raw[p["url"]]
        else:
            raws = [r["href"]]
        for raw in raws:
            if raw:
                todo[p["url"]].append((i, raw))
print("pages to re-check:", len(todo), flush=True)

ext = requests.Session()
ext.headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
if os.path.exists("/root/.ccr/ca-bundle.crt"):
    ext.verify = "/root/.ccr/ca-bundle.crt"

target_cache = {}


def target_ok(url):
    if url in target_cache:
        return target_cache[url]
    host = urlsplit(url).hostname or ""
    if host in INTERNAL_HOSTS:
        last = check(url)[-1]
        st = last.get("status")
        ok = isinstance(st, int) and st < 400
    elif "." not in host:
        ok, st = False, "bad-host"
    else:
        try:
            t = "https://" + url[7:] if url.startswith("http://") else url
            r = ext.get(t, timeout=30, allow_redirects=True)
            st = r.status_code
            ok = st < 400
        except requests.RequestException as e:
            ok, st = False, type(e).__name__
        time.sleep(0.5)
    target_cache[url] = (ok, st)
    return ok, st


def listing_empty(url):
    from bs4 import BeautifulSoup
    r = polite_get(url)
    view = BeautifulSoup(r.text, "html.parser").select_one("main .views-element-container")
    return r.status_code == 200 and view is not None and not view.select(".views-row, article, li")


results = []
for n, (page, items) in enumerate(sorted(todo.items())):
    try:
        r = polite_get(page)
        pst = r.status_code
        links = extract(page, r.text)[1] if pst == 200 else []
    except requests.RequestException as e:
        pst, links = None, []
    present = {l["raw"] for l in links}
    present_norm = {normalize(page, l["raw"]) for l in links if l["raw"] is not None}
    for i, raw in items:
        row = rows[i]
        rec = {"row": i, "cat": row["cat"], "page": page, "href": raw, "page_status": pst}
        if pst != 200:
            rec["state"] = "page_gone"
        elif raw not in present and not (row["cat"] == "listing_empty" and normalize(page, raw) in present_norm):
            rec["state"] = "fixed_link_changed"
        else:
            if row["cat"] == "listing_empty":
                rec["state"] = "still_broken" if listing_empty(normalize(page, raw)) else "fixed_target_works"
            elif row["cat"] == "malformed":
                rec["state"] = "still_broken"
            else:
                tgt = normalize(page, raw)
                ok, st = target_ok(tgt) if tgt else (False, None)
                rec["target_status"] = st
                rec["state"] = "fixed_target_works" if ok else "still_broken"
        results.append(rec)
    if n % 25 == 0:
        print(f"[{n}/{len(todo)}]", flush=True)

json.dump({"date": date.today().isoformat(), "results": results}, open(OUT, "w"), ensure_ascii=False, indent=1)
print("DONE", OUT, flush=True)
