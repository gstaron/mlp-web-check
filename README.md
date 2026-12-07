# Kontrola odkazů na www.mlp.cz

Seznam nefunkčních odkazů na webu Městské knihovny v Praze s návrhy oprav (kontrola z 22. 11. 2026).

**➜ [Přehled chyb – PREHLED.md](PREHLED.md)**
**➜ [Tabulka pro Excel – report/opravy.xlsx](report/opravy.xlsx)** (s filtry a sloupcem „Opraveno“ pro rozdělení práce)

Kontrola byla připravena s pomocí AI asistenta Claude (Anthropic). Skripty i surová data jsou v tomto repozitáři, takže ji lze kdykoli zopakovat.

## Obsah repozitáře

- `PREHLED.md` – přehled chyb seřazený podle priority
- `report/opravy.xlsx`, `report/opravy.csv` – totéž jako tabulka (jeden řádek = jedna stránka a jeden chybný odkaz)
- `report/report.json` – data přehledu
- `data/` – surová data z procházení webu
- `*.py`, `curl_verify.sh` – skripty kontroly

## Jak kontrolu zopakovat

Potřeba: Python 3 s balíčky `requests`, `beautifulsoup4`, `openpyxl`, a `curl`.

```
./weekly.sh     # úplná kontrola (~3 hodiny), aktualizuje PREHLED.md, report/ a vypíše souhrn změn
```

Kontrola běží automaticky jednou týdně. Rychlé ověření jen dříve nalezených chyb (bez hledání nových):

```
python3 recheck.py data report
python3 apply_recheck.py report data/recheck-RRRR-MM-DD.json
python3 compare.py report/report.prev.json report/report.json report/zmeny.json
python3 make_docs.py report
```
