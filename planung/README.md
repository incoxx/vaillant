# Planungspaket „Vaillant Wärmepumpen“

Vorauslegung von Luft/Wasser-Wärmepumpen im Modul Planung von anyPIM, mit den Artikeln aus IPEX.
**Überschlag mit Richtwerten, ersetzt keine Heizlastberechnung nach DIN EN 12831.**

## Einspielen

In anyPIM: **Planung ▸ Konfiguration ▸ Paket laden**, `vaillant-planung.zip` wählen, prüfen, einspielen. Oder:

```bash
php artisan pim:plan-package-import /pfad/zu/vaillant/planung/vaillant-planung.zip
```

Das ZIP ist vollständig: Es bringt den Artikelstamm aus IPEX mit (`01-ipex-artikel.json` = `../anypim-paket/ipex-anypim.json`)
und läuft in einem leeren System. Die ETIM-Klassifikation gehört nicht dazu (dafür `../anypim-paket/`).

## Inhalt

| Datei | Inhalt |
|---|---|
| `01-ipex-artikel.json` (nur im ZIP) | 14 Systeme, 26 Komponenten, Attribute aus IPEX, Hierarchie `ipex` |
| `paket/02-planungsattribute.json` | Angaben zum Haus (Wohnfläche, spezifische Heizlast, Personen, Heizsystem) und Wärmebedarf |
| `paket/03-konfiguration.json` | Planungstyp *Wärmepumpe*: Knotentypen, KI-Leitfaden (Fragen, Richtwerte je Gebäudestandard, Auswahlregel), Produktbereich *IPEX ▸ Systeme*, Zeichnung aus den IPEX-Maßen, Summen |
| `paket/04-baustein-<Artikel>.json` | ein freigegebener Baustein je System (Katalog *Vaillant Bausteine ▸ Wärmepumpen*), mit Steckbrief für die KI |
| `paket/05-projekt-*.json` | drei Beispielprojekte (unten) |
| `paket/06-idee.json` | Idee „Wärmepumpe für ein Einfamilienhaus mit 120 m²“ für *Aus Idee planen* |
| `paket/erwartung.json` | Erwartungswerte, von `erzeugen.py` unabhängig gerechnet |

## So rechnet die Planung

- **Wärmebedarf** = Wohnfläche × spezifische Heizlast / 1000 + Personen × 0,25 kW (Warmwasser). Die Position
  *Wärmebedarf* hat diese Mengenformel und den Wert 1 kW je Einheit; die Summe *Wärmebedarf (kW)* zeigt das Ergebnis.
- **Heizleistung** bei A-7/W35 (Fußbodenheizung) und A-7/W55 (Heizkörper) kommt aus den IPEX-Werten des Geräts.
  Beide Summen stehen neben dem Wärmebedarf; das Gerät reicht, wenn die passende Heizleistung mindestens so groß ist.
- Dazu Leistungsaufnahme, Gewicht, Schallleistung außen (Maximum) und COP; die Zeichnung zeigt das Gerät in seinen Maßen.
- **Zubehör** (Warmwasserspeicher, Pufferspeicher, Fundament, hydraulischer Anschluss) steht als offene Position da: Es ist
  nicht in IPEX.

Richtwerte der spezifischen Heizlast (W/m²): Passivhaus 15, KfW 40 30, Neubau ab 2016 35, Neubau 2002–2015 45,
Altbau saniert 60, teilsaniert 80, unsaniert 120.

## Projekte

| Projekt | Haus | Wärmebedarf | Gerät | Heizleistung |
|---|---|---|---|---|
| VAI-WP-EFH-120-NEUBAU | 120 m², Neubau, 3 Personen, Fußbodenheizung | 4,95 kW | 8000049527 | 5,59 kW bei A-7/W35 |
| VAI-WP-EFH-150-SANIERT | 150 m², Altbau saniert, 4 Personen, Heizkörper | 10,00 kW | 8000049686 | 10,89 kW bei A-7/W55 |
| VAI-WP-DHH-100-KFW | 100 m², KfW 40, 2 Personen, Fußbodenheizung | 3,50 kW | 8000049514 | 4,26 kW bei A-7/W35 |

Ein neues Haus: Projekt kopieren und Wohnfläche, Heizlast, Personen ändern; der Wärmebedarf rechnet sich neu, das Gerät
tauscht man über den passenden Baustein. Oder *Aus Idee planen* mit der gespeicherten Idee.

## Neu erzeugen

```bash
python3 planung/erzeugen.py
```

Liest `../anypim-paket/ipex-anypim.json`; nach einem neuen IPEX-Paket (`anypim-paket/erzeugen.sh`) neu laufen lassen.

## Offen

- Echte Artikelnamen und Preise (heute Name aus ETIM-Klasse und Artikelnummer, keine Preise).
- Zubehör als Artikel (Speicher, Konsolen, Hydraulik), dann als Bausteine statt offener Positionen.
- Normaußentemperatur je Standort: heute gilt A-7; für kältere Standorte den Punkt A-15 aus IPEX nutzen.
