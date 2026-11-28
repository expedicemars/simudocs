# Zdroje návodů, schémat a inventury

Všechno v `experimenty/`, tj. oba návody (DOCX + PDF), `Inventura_robobedna.xlsx` a `schemata/*.png`,
se generuje skripty z této složky. **Výstupy needitujte ručně.** Upravte zdroj a spusťte build.

## Spuštění

```bash
pip install pymupdf python-docx openpyxl      # Python 3.10+
sudo apt install libreoffice-writer libreoffice-calc librsvg2-bin fonts-dejavu
./build.sh                # oba návody + inventura
./build.sh rover          # jen návod Rover
./build.sh zavlazovani    # jen návod Zavlažování
./build.sh inventura      # jen tabulka
./build.sh schemata       # překreslit schemata/*.png (návody se pak musí sestavit znovu)
```

Proměnné prostředí: `PYTHON` (výchozí `python3`) a `SOFFICE` (výchozí `soffice`, cesta k LibreOffice).
Mezivýsledky se ukládají do `out/` (je v `.gitignore`). Najdete tam:
- `out/png/nahled_*.png`: náhled všech stran návodu, po každé změně ho zkontrolujte očima,
- `out/csv/`: listy inventury přepočtené v LibreOffice, slouží ke kontrole vzorců.

## Soubory

| Soubor | Co dělá |
|---|---|
| `rover.py`, `zavlazovani_doc.py` | Obsah návodů: nadpisy, odstavce, obrázky, tabulky |
| `common.py` | Sekce společné pro oba návody (zásady zapojování, BTS7960B, modul USB-C PD) a cesty k obrázkům (`IMG`) |
| `builder.py` | Stavba DOCX: obsah s čísly stran, popisky Obr./Tab., rámečky s upozorněním, nedělitelné mezery |
| `sablona.docx` | Šablona Expedice Mars. Použije se jen titulní strana a styly |
| `pagemap.py` | Najde čísla stran nadpisů v PDF (pro obsah, build proto běží dvakrát) |
| `sheet.py` | Náhled stran PDF do jednoho obrázku |
| `inventura.py` | Inventura. Data jsou v seznamu `items` |
| `draw/` | Schémata zapojení jako SVG (`svglib.py` = knihovna součástek), `pd_prepinace.py` = přepínače modulu PD |
| `img/` | Fotky a obrázky z původních návodů a z dratek.cz (modul USB-C PD) |

## Psaní textu návodu

- `d.h(1|2|3, "Nadpis", new_page=False)` je nadpis, který se sám propíše do obsahu.
- `d.para("text s **tučným**")` je odstavec, `d.bullets([...], numbered=False)` seznam.
- `d.note("**Pozor:** …")` je zvýrazněný rámeček (nerozdělí se přes stránku).
- `d.figure(IMG["klic"], "popisek", sirka_cm)` vloží obrázek, `d.table(hlavicka, radky, widths=[cm…])` tabulku, `d.table_caption("…")` její popisek.
- Na číslo příštího obrázku v textu odkazujte přes `nxt()`. Čísla nepište natvrdo.

## Inventura

- Hlavní list **Seznam** je jediný zdroj dat. Ostatní listy (Experimenty, Nákup, Robobedna,
  Krabička se senzory, Mimo simulaci) z něj vytahují řádky vzorci `INDEX`/`SMALL`, které fungují
  v Excelu, Google Sheets i LibreOffice. Nepoužívejte `FILTER` ani dynamická pole.
- Do Nákupu patří řádky se stavem „Koupit“ nebo „Objednáno“, do Experimentů řádky s vyplněným
  experimentem, do Robobedny a Mimo simulaci řádky podle sloupce Umístění.
- Barvy podmíněného formátování se zadávají přes `CF()`. Excel potřebuje u výplně `bgColor`.
- Pozor: když se tabulka upravuje přímo v Excelu (nebo v cloudu), `./build.sh inventura` ty změny přepíše.
  Před přegenerováním je převeďte do `inventura.py`.

## Známá omezení

- `draw/rover_senzory.py` vykreslí schéma s drobnými pixelovými rozdíly oproti `schemata/rover_senzory.png`
  (obsah je stejný).
- Nastavení přepínačů modulu USB-C PD pro 12 V (1 a 2 ON, 3 OFF) vychází z datasheetu CH224K.
  Na skutečném modulu zatím není ověřené.
