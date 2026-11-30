# Importpaket für anyPIM

Erzeugt von `erzeugen.sh` (anyPIM-Befehl `pim:ipex-import`) aus `../ipex/`, `../etim/` und `mappings.json`.
**Nur `mappings.json` wird von Hand gepflegt**, alles andere entsteht neu.

| Datei | Inhalt |
|---|---|
| `mappings.json` | gepflegte Mappings IPEX-Attribut → ETIM-Merkmal (Quelle: Name des IPEX-Attributs; Arten `direct`, `unit_convert`, `value_map`). Gilt für jeden ETIM-Stand |
| `paket.json` | Verzeichnis des Pakets (`anypim-ipex-paket/1`) |
| `ipex-anypim.json` | anypim-json: 194 Attribute, 14 Systeme, 26 Komponenten (gleicher Inhalt = ein Artikel), Beziehung „besteht aus“, Master-Hierarchie `ipex` |
| `etim-etim_10_0.json`, `etim-etim_9_0.json`, `etim-etim_8_0.json` | Ausschnitt je ETIM-Stand: Klasse EC012034 mit 88 / 68 / 64 Merkmalen |
| `etim-zuordnung.json` | Artikel → EC012034, 16 Mappings (3 aus den Werten abgeleitet, 13 aus `mappings.json`), direkte Werte aus `MAPPING.json` |
| `bericht.json` | Lücken: 20 Platzhalter 999.999, 12 leere Tupel, 14 erzeugte Artikelnamen; ETIM-Merkmale ohne Wert |

## Bauen und einspielen

```bash
ANYPIM=/var/www/anypim/app anypim-paket/erzeugen.sh             # nur das Paket schreiben
ANYPIM=/var/www/anypim/app anypim-paket/erzeugen.sh --import    # schreiben und einspielen
php artisan pim:ipex-import --aus-paket=/pfad/zu/vaillant/anypim-paket   # vorhandenes Paket einspielen
```

Über die Oberfläche (anyPIM ab dem Importpaket, Modul `etim`): den Ordner `anypim-paket` als ZIP unter
**Datenaustausch ▸ Importpaket** hochladen, prüfen, einspielen.

## Ergebnis (30.11.2026)

| Stand | Merkmale | Mappings | direkte Werte | gefüllt |
|---|---|---|---|---|
| ETIM 10 | 88 | 16 | 616 (aus `MAPPING.json`) | 840 von 1232 |
| ETIM 9 | 68 | 15 | 434 (aus ETIM 10 übernommen) | 644 von 952 |
| ETIM 8 | 64 | 13 | 406 (aus ETIM 10 übernommen) | 588 von 896 |

Direkte Werte aus ETIM 10 gelten in 9 und 8 nur, wo die Klasse das Merkmal dort mit derselben Einheit hat und ein
Wertecode (EV) dort gültig ist.

## Offen

- EF025891 (Lufttemperatur, Bereich) und EF006333 (max. Vorlauftemperatur) brauchen den oberen Wert eines
  IPEX-Bereichs; ein Mapping füllt nur „von“.
- EF005502 (Anschlussspannung) und EF000351 (Phasen) stecken im Code `400v_50hz`; dafür fehlt eine Zuordnung Code → Zahl.
- EF006343 (Schallpegel): IPEX liefert den Schallleistungspegel außen, Definition prüfen.
- Einheiten V, l/s und EU570480 gibt es in anyPIM noch nicht; diese Merkmale entstehen ohne Einheit.
- Echte Artikelnamen fehlen noch (heute: ETIM-Klasse + IPEX-ID).
