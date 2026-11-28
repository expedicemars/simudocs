#!/bin/bash
# Sestavení výstupů do experimenty/.
#   ./build.sh            vše (návody + inventura)
#   ./build.sh rover | zavlazovani | inventura | schemata
# Proměnné: PYTHON (výchozí python3), SOFFICE (výchozí soffice; LibreOffice pro DOCX -> PDF)
set -euo pipefail
Z="$(cd "$(dirname "$0")" && pwd)"
E="$(dirname "$Z")"                 # experimenty/
OUT="$Z/out"                        # mezivýsledky (v .gitignore)
PY="${PYTHON:-python3}"
SOFFICE="${SOFFICE:-soffice}"
mkdir -p "$OUT/png"
cd "$Z"

pdf() {  # pdf soubor.docx -> soubor.pdf ve stejné složce
  (cd "$(dirname "$1")" && "$SOFFICE" --headless --convert-to pdf "$(basename "$1")" >/dev/null 2>&1)
  [ -f "${1%.docx}.pdf" ] || { echo "LibreOffice nevytvořil PDF z $1" >&2; exit 1; }
}

navod() {  # navod skript.py jmeno Cil
  local script=$1 name=$2 target=$3
  # 1. průchod: zjistit čísla stran nadpisů, 2. průchod: doplnit je do obsahu
  "$PY" "$script" sablona.docx "$OUT/$name.docx" -
  pdf "$OUT/$name.docx"
  "$PY" pagemap.py "$OUT/$name.pdf" "$OUT/$name.docx" "$OUT/pm_$name.json"
  "$PY" "$script" sablona.docx "$OUT/$name.docx" "$OUT/pm_$name.json"
  pdf "$OUT/$name.docx"
  "$PY" pagemap.py "$OUT/$name.pdf" "$OUT/$name.docx" "$OUT/pm2_$name.json" >/dev/null
  if ! diff -q "$OUT/pm_$name.json" "$OUT/pm2_$name.json" >/dev/null; then
    echo "VAROVÁNÍ: čísla stran v obsahu se po 2. průchodu změnila – spusťte build znovu." >&2
  fi
  "$PY" sheet.py "$OUT/$name.pdf" "$OUT/png/nahled_$name.png"
  cp "$OUT/$name.docx" "$E/$target.docx"
  cp "$OUT/$name.pdf" "$E/$target.pdf"
  echo "hotovo: $target.pdf (náhled stran: zdroje/out/png/nahled_$name.png)"
}

inventura() {
  "$PY" inventura.py "$E/Inventura_robobedna.xlsx"
  # kontrola vzorců: přepočet v LibreOffice a export listů do CSV
  rm -rf "$OUT/csv" && mkdir -p "$OUT/csv"
  cp "$E/Inventura_robobedna.xlsx" "$OUT/csv/in.xlsx"
  (cd "$OUT/csv" && "$SOFFICE" --headless --convert-to \
    'csv:Text - txt - csv (StarCalc):44,34,76,1,,0,false,true,false,false,false,-1' in.xlsx >/dev/null 2>&1)
  if grep -l -e '#REF' -e '#NAME' -e 'Err:' "$OUT"/csv/*.csv; then echo "CHYBA ve vzorcích (viz CSV výše)" >&2; exit 1; fi
  echo "hotovo: Inventura_robobedna.xlsx (přepočtené listy: zdroje/out/csv/)"
}

schemata() {
  S="$E/schemata"
  for f in rover_pohon rover_senzory zavlazovani; do
    "$PY" draw/$f.py "$Z/draw" "$OUT/$f.svg" && rsvg-convert "$OUT/$f.svg" -o "$S/$f.png"
  done
  "$PY" draw/moduly.py "$Z/draw" "$OUT"
  for f in bts7960_pinout esp32s3_pinout bmp280_modul; do rsvg-convert "$OUT/$f.svg" -o "$S/$f.png"; done
  "$PY" draw/pd_prepinace.py "$OUT/pd_prepinace.svg" && rsvg-convert -z 2 "$OUT/pd_prepinace.svg" -o "$S/pd_prepinace.png"
  echo "hotovo: schemata/*.png"
}

case "${1:-all}" in
  rover) navod rover.py rover Navod_Rover ;;
  zavlazovani) navod zavlazovani_doc.py zavlazovani Navod_Zavlazovani ;;
  inventura) inventura ;;
  schemata) schemata ;;
  all) navod rover.py rover Navod_Rover; navod zavlazovani_doc.py zavlazovani Navod_Zavlazovani; inventura ;;
  *) echo "použití: $0 [all|rover|zavlazovani|inventura|schemata]" >&2; exit 2 ;;
esac
