#!/usr/bin/env python3
"""Fetch filtered event listings linked from content and detect empty results / errors."""
import json, sys, time
from urllib.parse import urlsplit, parse_qsl
from bs4 import BeautifulSoup
from crawler import polite_get

D = sys.argv[1] if len(sys.argv) > 1 else "data"
def collect_links():
    """Links to filtered event listings (any page region) -> {url: [[page, text], ...]}."""
    from collections import defaultdict
    from crawler import normalize
    c = defaultdict(set)
    for line in open(f"{D}/pages.jsonl"):
        p = json.loads(line)
        for x in p["links"]:
            n = normalize(p.get("final") or p["url"], x["raw"]) if x["raw"] is not None else None
            if n and urlsplit(n).hostname in ("www.mlp.cz", "mlp.cz") and "/akce" in urlsplit(n).path and urlsplit(n).query:
                c[n].add((p["url"], x["text"]))
    out = {k: sorted(v) for k, v in c.items()}
    json.dump(out, open(f"{D}/akce_links.json", "w"), ensure_ascii=False, indent=1)
    return out


links = collect_links()
try:
    out = json.load(open(f"{D}/listings.json"))
except FileNotFoundError:
    out = {}
for u, refs in links.items():
    p = urlsplit(u)
    if p.hostname not in ("www.mlp.cz", "mlp.cz"):
        continue
    keys = {k for k, _ in parse_qsl(p.query, keep_blank_values=True)}
    if not keys & {"nid_entityreference_filter", "field_event_type_target_id"}:
        continue
    if u in out:
        out[u]["refs"] = refs
        continue
    try:
        r = polite_get(u)
        soup = BeautifulSoup(r.text, "html.parser")
        view = soup.select_one("main .views-element-container")
        items = len(view.select(".views-row, article, li")) if view else None
        txt = " ".join(view.get_text(" ", strip=True).split())[:200] if view else ""
        out[u] = {"status": r.status_code, "items": items, "text": txt, "refs": refs}
    except Exception as e:
        out[u] = {"status": None, "error": str(e)[:200], "refs": refs}
    print(out[u].get("status"), out[u].get("items"), u, flush=True)
json.dump(out, open(f"{D}/listings.json", "w"), ensure_ascii=False, indent=1)
