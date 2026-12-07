#!/bin/bash
# Full weekly link check of www.mlp.cz (takes ~3 hours: the crawler waits 1 s between requests per robots.txt).
# Usage: ./weekly.sh            -> data/runs/YYYY-MM-DD, updates report/ and PREHLED.md, prints a short summary
set -euo pipefail
cd "$(dirname "$0")"
D="data/runs/$(date +%F)"
mkdir -p "$D"
log() { echo "[$(date +%T)] $*"; }

log "crawl";            python3 crawler.py "$D" > "$D/crawl.log" 2>&1
log "analyze";          python3 analyze.py "$D" > "$D/analyze.log"
log "external";         python3 check_external.py "$D" > "$D/external.log" 2>&1
log "external recheck"; python3 recheck_external.py "$D" >> "$D/external.log" 2>&1
log "external curl";    ./curl_verify.sh < "$D/ambiguous.txt" > "$D/external3.tsv"
log "listings";         python3 check_listings.py "$D" > "$D/listings.log" 2>&1

cp report/report.json report/report.prev.json
log "report";           python3 build_report.py "$D" report > /dev/null
python3 verify_suggestions.py "$D" report > /dev/null && python3 build_report.py "$D" report > /dev/null
python3 compare.py report/report.prev.json report/report.json report/zmeny.json
python3 make_docs.py report > /dev/null
python3 summary.py report
log "done"
