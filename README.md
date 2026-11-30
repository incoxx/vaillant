# Vaillant: IPEX, ETIM und anyPIM

Daten und Unterlagen für die Übernahme der Vaillant-Produktdaten (IPEX) nach anyPIM und die Klassifikation nach
ETIM 8, 9 und 10 nebeneinander.

## Aufbau

| Ordner | Inhalt |
|---|---|
| `ipex/` | Export aus dem Vaillant-PIM (IPEX): `ipex_data.json` (14 Artikel mit Komponenten und Kennwerttabellen), `MAPPING.json` (ETIM-Klasse und ETIM-10-Werte je Artikel), `ipex_etim.xlsx` (Merkmale mit Wert, Anzeigewert, Grund ohne Wert) |
| `etim/8.0/`, `etim/9.0/`, `etim/10.0/` | ETIM-Lieferungen je Stand (CSV, international/Englisch); in 10.0 dazu die IXF-Datei HVAC (nur Italienisch) und die deutschen Klassennamen (`Klassendefinitionen-ETIM-10-0-2025-12-04.xlsx`) |
| `etim/xchange/` | ETIM xChange 2.0: Guideline (Deutsch), Schema, Codelisten, länderspezifische Felder und Guidelines |
| `etim/bmecat/` | ETIM BMEcat: länderspezifische Regelungen |
| `country-hub/` | ETIM Country Hub: Konzept, Entscheidungspapier, Review Vaillant |
| `analyse/` | Analyse IPEX ↔ ETIM für EC012034 (Füllgrad, ableitbare Werte, Datenqualität) |
| `anypim-paket/` | Importpaket für anyPIM, erzeugt aus den Ordnern oben (siehe `anypim-paket/README.md`) |

## Ablauf

```
ipex/ipex_data.json ─┐
ipex/MAPPING.json  ──┼─► pim:ipex-import ─► anypim-paket/ ─► anyPIM: Master-Hierarchie „ipex“ (Systeme, Komponenten)
etim/*/…csv*.zip   ──┤                                       + ETIM 8 / 9 / 10 je eine Ausgabehierarchie
anypim-paket/mappings.json ┘                                 + Mappings IPEX → ETIM je Stand
```

Anleitung in anyPIM: `docs/guides/ipex-etim-import.md`.
