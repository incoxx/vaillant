#!/usr/bin/env python3
"""Planungspaket „Vaillant Wärmepumpen“ für anyPIM erzeugen.

    python3 planung/erzeugen.py

Liest den Artikelstamm aus ../anypim-paket/ipex-anypim.json (erzeugt von pim:ipex-import) und schreibt nach
planung/paket/ die Dateien des Planungspakets sowie planung/vaillant-planung.zip (mit dem Artikelstamm als
01-ipex-artikel.json). In anyPIM: Planung ▸ Konfiguration ▸ Paket laden, oder
php artisan pim:plan-package-import planung/vaillant-planung.zip

Rechnet die Erwartungswerte (erwartung.json) unabhängig von anyPIM nach.
"""
import json
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = HERE / 'paket'
IPEX = REPO / 'anypim-paket' / 'ipex-anypim.json'
EXPORTED = '2026-11-30T12:00:00+00:00'
TYPE = 'waermepumpe'
CATALOG = {'hierarchy': 'vaillant_bausteine', 'hierarchy_name': 'Vaillant Bausteine', 'path': ['Wärmepumpen']}
WARMWASSER_KW_JE_PERSON = 0.25

# IPEX-Attribute (Name im Artikelstamm) für Summen und Zeichnung
IPEX_ATTRIBUTES = {
    'a7w35': 'Heizleistung für A-7/W35 (Nach EN 14511)',
    'a7w55': 'Heizleistung für A-7/W55 (Nach EN 14511)',
    'cop': 'Leistungszahl (COP) für A7/W35 bei ΔT=5 K (Nach EN 14511)',
    'power': 'Elektrische Leistungsaufnahme (max)',
    'sound': 'Schallleistungspegel (außen) (max)',
    'width': 'Breite (ohne Verpackung)',
    'height': 'Höhe (ohne Verpackung)',
    'depth': 'Tiefe (ohne Verpackung)',
    'weight': 'Gewicht (ohne Verpackung)',
    'voltage': 'Elektrische Spannungsversorgung',
}

# Richtwerte der spezifischen Heizlast je Gebäudestandard (W/m² Wohnfläche); Überschlag, keine Heizlastberechnung
HEIZLAST = [
    ('Passivhaus', 15),
    ('Neubau KfW 40 / Effizienzhaus', 30),
    ('Neubau ab 2016 (GEG)', 35),
    ('Neubau 2002–2015 (EnEV)', 45),
    ('Altbau saniert (Dämmung, neue Fenster)', 60),
    ('Altbau teilsaniert', 80),
    ('Altbau unsaniert', 120),
]

PROJECTS = [
    {
        'code': 'VAI-WP-EFH-120-NEUBAU', 'name_de': 'Einfamilienhaus 120 m², Neubau, Fußbodenheizung',
        'name_en': 'Detached house 120 m², new build, underfloor heating',
        'description_de': 'Neubau nach GEG, 120 m² Wohnfläche, drei Personen, Fußbodenheizung (Vorlauf 35 °C). Außenaufstellung im Garten.',
        'description_en': 'New build (GEG), 120 m² living space, three persons, underfloor heating (flow 35 °C). Installed outdoors in the garden.',
        'area': 120, 'specific': 35, 'persons': 3, 'system': 'Fußbodenheizung',
    },
    {
        'code': 'VAI-WP-EFH-150-SANIERT', 'name_de': 'Einfamilienhaus 150 m², saniert, Heizkörper',
        'name_en': 'Detached house 150 m², renovated, radiators',
        'description_de': 'Altbau von 1985, Dämmung und neue Fenster, 150 m², vier Personen, Heizkörper (Vorlauf 55 °C). Ersetzt einen Gaskessel.',
        'description_en': 'Built 1985, insulated with new windows, 150 m², four persons, radiators (flow 55 °C). Replaces a gas boiler.',
        'area': 150, 'specific': 60, 'persons': 4, 'system': 'Heizkörper',
    },
    {
        'code': 'VAI-WP-DHH-100-KFW', 'name_de': 'Doppelhaushälfte 100 m², KfW 40, Fußbodenheizung',
        'name_en': 'Semi-detached house 100 m², KfW 40, underfloor heating',
        'description_de': 'Effizienzhaus KfW 40, 100 m², zwei Personen, Fußbodenheizung. Wenig Platz an der Grundstücksgrenze: Schall beachten.',
        'description_en': 'Efficiency house KfW 40, 100 m², two persons, underfloor heating. Little space at the property line: mind the noise.',
        'area': 100, 'specific': 30, 'persons': 2, 'system': 'Fußbodenheizung',
    },
]


def number(text):
    value = float(text)
    return int(value) if value.is_integer() else value


def de(value, digits=2):
    return f'{value:,.{digits}f}'.replace(',', ' ').replace('.', ',').replace(' ', '.')


def load_ipex():
    data = json.loads(IPEX.read_text(encoding='utf-8'))
    by_name = {a['name_de']: a['technical_name'] for a in data['attributes']}
    missing = [name for name in IPEX_ATTRIBUTES.values() if name not in by_name]
    if missing:
        raise SystemExit('Im Artikelstamm fehlen: ' + ', '.join(missing))
    attributes = {key: by_name[name] for key, name in IPEX_ATTRIBUTES.items()}
    systems = {p['sku']: p for p in data['products'] if p['product_type'] == 'ipex_system'}
    values = {sku: {} for sku in systems}
    for value in data['product_attribute_values']:
        if value['sku'] in systems and value.get('index', 0) == 0:
            values[value['sku']].setdefault(value['attribute'], value['value'])
    devices = []
    for sku in sorted(systems):
        v = values[sku]
        get = lambda key: v.get(attributes[key])
        devices.append({
            'sku': sku,
            'name': systems[sku]['name'],
            'a7w35': number(get('a7w35')), 'a7w55': number(get('a7w55')), 'cop': number(get('cop')),
            'power': number(get('power')), 'sound': number(get('sound')), 'weight': number(get('weight')),
            'width': number(get('width')), 'height': number(get('height')), 'depth': number(get('depth')),
            'voltage': '400 V' if str(get('voltage')).startswith('400') else '230 V',
        })
    return attributes, devices


def master(attributes):
    """Attribute der Planung: Angaben zum Haus (Parameter) und der Wärmebedarf (Wert der Bedarfsposition)."""
    def attribute(name, de_, en, group, description, data_type='Number'):
        return {'technical_name': name, 'name_de': de_, 'name_en': en, 'data_type': data_type, 'attribute_group': group, 'description': description}
    return {
        '_meta': {'format': 'anypim-json', 'version': '1.0', 'exported_at': EXPORTED,
                  'sections': ['unit_groups', 'units', 'attribute_groups', 'attributes']},
        'unit_groups': [{'technical_name': 'piece', 'name_de': 'Anzahl', 'name_en': 'Count'}],
        'units': [{'technical_name': 'piece', 'abbreviation': 'Stk', 'unit_group': 'piece', 'conversion_factor': 1, 'is_base_unit': True}],
        'attribute_groups': [
            {'technical_name': 'wp_projekt', 'name_de': 'Wärmepumpe: Haus', 'name_en': 'Heat pump: house'},
            {'technical_name': 'wp_auslegung', 'name_de': 'Wärmepumpe: Auslegung', 'name_en': 'Heat pump: sizing'},
        ],
        'attributes': [
            attribute('wp_wohnflaeche_m2', 'Wohnfläche (m²)', 'Living space (m²)', 'wp_projekt', 'beheizte Wohnfläche'),
            attribute('wp_spez_heizlast_w_m2', 'Spezifische Heizlast (W/m²)', 'Specific heat load (W/m²)', 'wp_projekt',
                      'Richtwert nach Gebäudestandard, z. B. Neubau 35, Altbau saniert 60, unsaniert 120 W/m²'),
            attribute('wp_personen', 'Personen im Haushalt', 'Persons in the household', 'wp_projekt', 'für den Warmwasserbedarf (0,25 kW je Person)'),
            attribute('wp_heizsystem', 'Heizsystem', 'Heating system', 'wp_projekt',
                      'Fußbodenheizung (Vorlauf 35 °C, Heizleistung bei A-7/W35) oder Heizkörper (Vorlauf 55 °C, A-7/W55)', 'String'),
            attribute('wp_waermebedarf_kw', 'Wärmebedarf (kW)', 'Heat demand (kW)', 'wp_auslegung',
                      'Heizlast und Warmwasser; je Einheit der Bedarfsposition 1 kW, deren Menge die Formel rechnet'),
        ],
    }


def config(attributes):
    rule = lambda attribute, de_, en, order, mode='sum', **extra: {
        'plan_type': TYPE, 'attribute': attribute, 'label_de': de_, 'label_en': en, 'mode': mode, 'sort_order': order,
        'missing': 'ignore', 'scale_by_quantity': mode == 'sum', 'quantity_basis': 'gross', **extra}
    heizlast = '; '.join(f'{name} {value}' for name, value in HEIZLAST)
    return {
        'format': 'anypim-plan-config/1',
        'exported_at': EXPORTED,
        'plan_types': [{
            'technical_name': TYPE,
            'name_de': 'Wärmepumpe',
            'name_en': 'Heat pump',
            'description': 'Vorauslegung von Luft/Wasser-Wärmepumpen (Vaillant, Daten aus IPEX): Wärmebedarf aus Wohnfläche, '
                           'Gebäudestandard und Personen, passendes Gerät nach Heizleistung bei A-7, offene Positionen für Zubehör. '
                           'Überschlag mit Richtwerten, ersetzt keine Heizlastberechnung nach DIN EN 12831.',
            'icon': 'heater',
            'color': '#0E7490',
            'terminology': {
                'de': {'plan': 'Wärmepumpen-Projekt', 'plans': 'Wärmepumpen-Projekte', 'template': 'Baustein', 'templates': 'Bausteine', 'node': 'Position', 'nodes': 'Positionen'},
                'en': {'plan': 'Heat pump project', 'plans': 'Heat pump projects', 'template': 'Building block', 'templates': 'Building blocks', 'node': 'Item', 'nodes': 'Items'},
            },
            'ai_guide': {
                'questions': [
                    {'question': 'Wie groß ist die beheizte Wohnfläche?', 'default': '120 m²'},
                    {'question': 'Welcher Gebäudestandard?', 'default': 'Neubau ab 2016 (GEG)', 'options': [name for name, _ in HEIZLAST]},
                    {'question': 'Wie viele Personen leben im Haushalt?', 'default': '3'},
                    {'question': 'Welches Heizsystem?', 'default': 'Fußbodenheizung', 'options': ['Fußbodenheizung', 'Heizkörper']},
                    {'question': 'Ist für den Anschluss Drehstrom (400 V) vorhanden?', 'default': 'ja', 'options': ['ja', 'nein, nur 230 V']},
                ],
                'rules': [
                    f'Spezifische Heizlast nach Gebäudestandard (W/m², Richtwerte): {heizlast}. Parameter wp_spez_heizlast_w_m2.',
                    f'Wärmebedarf (kW) = Wohnfläche × spezifische Heizlast / 1000 + Personen × {de(WARMWASSER_KW_JE_PERSON)} (Warmwasser). '
                    'Als Position „Wärmebedarf“ (Knotentyp bedarf) mit der Mengenformel '
                    f'{{plan.wp_wohnflaeche_m2}} * {{plan.wp_spez_heizlast_w_m2}} / 1000 + {{plan.wp_personen}} * {WARMWASSER_KW_JE_PERSON} '
                    'und dem Wert wp_waermebedarf_kw = 1.',
                    'Gerät: das kleinste System, dessen Heizleistung bei A-7 mindestens den Wärmebedarf deckt; '
                    'Fußbodenheizung → Heizleistung bei A-7/W35, Heizkörper → bei A-7/W55. Als Baustein VAI-WP-<Artikelnummer> einbinden.',
                    'Ohne Drehstrom nur Geräte mit 230 V wählen.',
                    'Bei wenig Abstand zum Nachbarn das Gerät mit der kleinsten Schallleistung wählen und auf den Flüsterbetrieb hinweisen.',
                    'Zubehör als offene Position: Warmwasserspeicher (50 l je Person, mindestens 150 l), bei Heizkörpern ein Pufferspeicher, '
                    'Fundament oder Wandkonsole, hydraulischer Anschluss.',
                ],
                'examples': [
                    {'label': 'Neubau 120 m²', 'text': 'Einfamilienhaus mit 120 m², Neubau nach GEG, Fußbodenheizung, drei Personen. Welche Wärmepumpe passt?'},
                    {'label': 'Altbau mit Heizkörpern', 'text': 'Haus von 1985, 150 m², gedämmt und neue Fenster, Heizkörper, vier Personen. Der Gaskessel soll raus.'},
                ],
            },
            'allows_templates': True,
            'allows_instances': True,
            'currency': 'EUR',
            'sort_order': 70,
            'is_active': True,
            'default_attribute_groups': ['wp_projekt'],
            'base_unit_group': 'piece',
            'default_base_unit': 'piece:piece',
            'geometry_attributes': {'width': attributes['width'], 'height': attributes['height'], 'depth': attributes['depth']},
            'product_categories': [{'hierarchy': 'ipex', 'path': '/Systeme/'}],
            'node_types': [
                {'technical_name': 'bereich', 'name_de': 'Bereich', 'name_en': 'Area', 'behavior': 'group', 'color': '#64748B', 'counts_in_total': True, 'sort_order': 10, 'default_attribute_groups': []},
                {'technical_name': 'bedarf', 'name_de': 'Wärmebedarf', 'name_en': 'Heat demand', 'behavior': 'group', 'color': '#DC2626', 'counts_in_total': True, 'sort_order': 20, 'default_attribute_groups': ['wp_auslegung']},
                {'technical_name': 'geraet', 'name_de': 'Gerät', 'name_en': 'Unit', 'behavior': 'item', 'color': '#0E7490', 'counts_in_total': True, 'sort_order': 30, 'default_attribute_groups': []},
                {'technical_name': 'baustein', 'name_de': 'Baustein', 'name_en': 'Building block', 'behavior': 'reference', 'color': '#2563EB', 'counts_in_total': True, 'sort_order': 40, 'default_attribute_groups': []},
                {'technical_name': 'offen', 'name_de': 'Position offen', 'name_en': 'Open item', 'behavior': 'placeholder', 'color': '#F59E0B', 'counts_in_total': True, 'sort_order': 50, 'default_attribute_groups': []},
            ],
        }],
        'rollup_rules': [
            rule('wp_waermebedarf_kw', 'Wärmebedarf (kW)', 'Heat demand (kW)', 0),
            rule(attributes['a7w35'], 'Heizleistung A-7/W35', 'Heat output A-7/W35', 10),
            rule(attributes['a7w55'], 'Heizleistung A-7/W55', 'Heat output A-7/W55', 20),
            rule(attributes['power'], 'Elektrische Leistungsaufnahme (max)', 'Electrical power consumption (max)', 30),
            rule(attributes['weight'], 'Gewicht', 'Weight', 40),
            rule(attributes['sound'], 'Schallleistung außen (max)', 'Sound power outdoor (max)', 50, mode='max'),
            rule(attributes['cop'], 'COP A7/W35', 'COP A7/W35', 60, mode='min'),
        ],
    }


def template(device):
    size = de(device['a7w35'])
    return {
        'format': 'anypim-plan/1',
        'exported_at': EXPORTED,
        'plan': {
            'type': TYPE, 'kind': 'template', 'code': f"VAI-WP-{device['sku']}",
            'name_de': f"Luft/Wasser-Wärmepumpe {size} kW, {device['voltage']} ({device['sku']})",
            'name_en': f"Air/water heat pump {size.replace(',', '.')} kW, {device['voltage']} ({device['sku']})",
            'description_de': f"Monoblock-Wärmepumpe {device['sku']}: Heizleistung {de(device['a7w35'])} kW bei A-7/W35 und "
                              f"{de(device['a7w55'])} kW bei A-7/W55, COP {de(device['cop'])} bei A7/W35, {device['voltage']}, "
                              f"Schallleistung außen bis {de(device['sound'], 1)} dB(A), {device['weight']} kg.",
            'description_en': f"Monobloc heat pump {device['sku']}: heat output {device['a7w35']} kW at A-7/W35 and "
                              f"{device['a7w55']} kW at A-7/W55, COP {device['cop']} at A7/W35, {device['voltage']}, "
                              f"outdoor sound power up to {device['sound']} dB(A), {device['weight']} kg.",
            'base_quantity': 1, 'base_unit': 'piece:piece', 'currency': 'EUR',
            'status': 'released', 'revision': 1, 'revision_label': 'Rev. 1',
            'catalog': CATALOG,
            'ai_profile': {
                'summary': f"{size} kW bei A-7/W35, {de(device['a7w55'])} kW bei A-7/W55, {device['voltage']}",
                'use_when': [f"Wärmebedarf bis {size} kW mit Fußbodenheizung", f"bis {de(device['a7w55'])} kW mit Heizkörpern"],
                'not_when': ['Drehstrom fehlt'] if device['voltage'] == '400 V' else [],
                'includes': ['Monoblock-Außeneinheit mit Verdichter- und Heizeinheit'],
            },
            'geometry': {'layout': 'row', 'gap': 0, 'align': 'start'},
        },
        'nodes': [{
            'type': 'geraet', 'name_de': 'Wärmepumpe', 'name_en': 'Heat pump',
            'product': {'sku': device['sku']}, 'quantity': 1, 'unit': 'piece:piece',
            'match_status': 'confirmed', 'match_reason': f"{size} kW bei A-7/W35",
        }],
    }


def choose(devices, demand, system):
    key = 'a7w35' if system == 'Fußbodenheizung' else 'a7w55'
    fitting = sorted((d for d in devices if d[key] >= demand), key=lambda d: (d[key], d['sku']))
    if not fitting:
        raise SystemExit(f'Kein Gerät deckt {demand} kW ({key})')
    return fitting[0], key


def project(spec, devices):
    demand = round(spec['area'] * spec['specific'] / 1000 + spec['persons'] * WARMWASSER_KW_JE_PERSON, 4)
    device, key = choose(devices, demand, spec['system'])
    storage = max(150, spec['persons'] * 50)
    formula = f'{{plan.wp_wohnflaeche_m2}} * {{plan.wp_spez_heizlast_w_m2}} / 1000 + {{plan.wp_personen}} * {WARMWASSER_KW_JE_PERSON}'
    open_items = [('Warmwasserspeicher', f'{storage} l (50 l je Person, mindestens 150 l)')]
    if spec['system'] == 'Heizkörper':
        open_items.append(('Pufferspeicher', 'Heizkörper: Pufferspeicher für Abtauung und Mindestvolumenstrom'))
    open_items += [('Fundament oder Wandkonsole', f"Außeneinheit {device['weight']} kg, {device['width']} × {device['depth']} mm"),
                   ('Hydraulischer Anschluss', 'Vor- und Rücklauf, Kondensatablauf')]
    doc = {
        'format': 'anypim-plan/1',
        'exported_at': EXPORTED,
        'plan': {
            'type': TYPE, 'kind': 'instance', 'code': spec['code'],
            'name_de': spec['name_de'], 'name_en': spec['name_en'],
            'description_de': spec['description_de'], 'description_en': spec['description_en'],
            'base_quantity': 1, 'base_unit': 'piece:piece', 'currency': 'EUR',
            'geometry': {'layout': 'row', 'gap': 500, 'align': 'start'},
            'parameters': [
                {'attribute': 'wp_wohnflaeche_m2', 'value': spec['area']},
                {'attribute': 'wp_spez_heizlast_w_m2', 'value': spec['specific']},
                {'attribute': 'wp_personen', 'value': spec['persons']},
                {'attribute': 'wp_heizsystem', 'value': spec['system']},
            ],
        },
        'nodes': [
            {'type': 'bedarf', 'name_de': 'Wärmebedarf', 'name_en': 'Heat demand', 'quantity': 1, 'unit': 'piece:piece',
             'quantity_formula': formula,
             'values': [{'attribute': 'wp_waermebedarf_kw', 'value': 1}],
             'match_reason': 'Heizlast (Wohnfläche × W/m²) und Warmwasser (0,25 kW je Person)'},
            {'type': 'bereich', 'name_de': 'Außenaufstellung', 'name_en': 'Outdoor installation', 'quantity': 1, 'unit': 'piece:piece',
             'children': [{'type': 'baustein', 'name_de': 'Wärmepumpe', 'name_en': 'Heat pump',
                           'template': {'code': f"VAI-WP-{device['sku']}"}, 'quantity': 1, 'unit': 'piece:piece',
                           'match_reason': f"kleinstes Gerät mit Heizleistung bei {key.upper().replace('A7W', 'A-7/W')} ≥ {de(demand)} kW: {de(device[key])} kW"}]},
            {'type': 'bereich', 'name_de': 'Zubehör', 'name_en': 'Accessories', 'quantity': 1, 'unit': 'piece:piece',
             'children': [{'type': 'offen', 'name_de': name, 'quantity': 1, 'unit': 'piece:piece', 'match_reason': reason} for name, reason in open_items]},
        ],
    }
    expected = {
        'waermebedarf_kw': demand, 'betriebspunkt': key, 'geraet': device['sku'],
        'heizleistung_a7w35_kw': device['a7w35'], 'heizleistung_a7w55_kw': device['a7w55'],
        'leistungsaufnahme_kw': device['power'], 'gewicht_kg': device['weight'], 'schall_db': device['sound'],
        'reserve_kw': round(device[key] - demand, 4), 'offene_positionen': len(open_items),
    }
    return doc, expected


def write(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return name


def main():
    attributes, devices = load_ipex()
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob('*.json'):
        old.unlink()
    files = [write('paket.json', {
        'format': 'anypim-plan-paket/1',
        'name': 'Vaillant Wärmepumpen',
        'description': f'Planungstyp Wärmepumpe, {len(devices)} Bausteine aus IPEX, drei Beispielprojekte und eine Idee',
    })]
    files.append(write('02-planungsattribute.json', master(attributes)))
    files.append(write('03-konfiguration.json', config(attributes)))
    for device in devices:
        files.append(write(f"04-baustein-{device['sku']}.json", template(device)))
    expected = {}
    for spec in PROJECTS:
        doc, expected[spec['code']] = project(spec, devices)
        files.append(write(f"05-projekt-{spec['code'].lower().removeprefix('vai-wp-')}.json", doc))
    files.append(write('06-idee.json', {
        'name': 'Wärmepumpe für ein Einfamilienhaus mit 120 m²',
        'plan_type': TYPE,
        'text': 'Wir bauen ein Einfamilienhaus mit 120 m² Wohnfläche, energieeffizient nach GEG, mit Fußbodenheizung. '
                'Wir sind drei Personen. Welche Wärmepumpe passt, und was brauchen wir noch dazu?',
    }))
    write('erwartung.json', {'hinweis': 'von erzeugen.py unabhängig von anyPIM gerechnet', 'projekte': expected})

    zip_path = HERE / 'vaillant-planung.zip'
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.write(IPEX, 'vaillant-planung/01-ipex-artikel.json')
        for name in sorted(files) + ['erwartung.json']:
            archive.write(OUT / name, f'vaillant-planung/{name}')
    print(f'{len(files)} Dateien in {OUT.relative_to(REPO)}, ZIP {zip_path.relative_to(REPO)} ({zip_path.stat().st_size // 1024} KB)')
    for code, values in expected.items():
        print(f"  {code}: Bedarf {de(values['waermebedarf_kw'])} kW → {values['geraet']} ({de(values['heizleistung_' + ('a7w35' if values['betriebspunkt'] == 'a7w35' else 'a7w55') + '_kw'])} kW)")


if __name__ == '__main__':
    main()
