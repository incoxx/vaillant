#!/usr/bin/env bash
# Importpaket für anyPIM neu bauen: aus dem IPEX-Export, der ETIM-Zuordnung von IPEX, den ETIM-Lieferungen
# 8, 9 und 10 und den gepflegten Mappings (mappings.json).
#
#   ANYPIM=/pfad/zu/anypim anypim-paket/erzeugen.sh            # nur das Paket schreiben
#   ANYPIM=/pfad/zu/anypim anypim-paket/erzeugen.sh --import   # schreiben und in anyPIM einspielen
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
ANYPIM="${ANYPIM:?ANYPIM=/pfad/zu/anypim setzen}"
MODE="--nur-paket"
[[ "${1:-}" == "--import" ]] && MODE=""

cd "$ANYPIM"
php -d memory_limit=2G artisan pim:ipex-import "$REPO/ipex/ipex_data.json" \
    --etim-zuordnung="$REPO/ipex/MAPPING.json" \
    --etim="$REPO/etim/10.0/ETIM-10_0-csv_ei.zip" \
    --etim="$REPO/etim/9.0/ETIM-9_0-csv_ei.zip" \
    --etim="$REPO/etim/8.0/ETIM-8-0-EWT-EI-csv.zip" \
    --klassennamen="$REPO/etim/10.0/Klassendefinitionen-ETIM-10-0-2025-12-04.xlsx" \
    --mappings="$REPO/anypim-paket/mappings.json" \
    --paket="$REPO/anypim-paket" $MODE
