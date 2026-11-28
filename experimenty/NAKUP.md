# Nákupní seznam – experimenty Rover a Zavlažování

Ceny z dratek.cz, ověřené 27. 11. 2026 (můžou se změnit). Živá verze je
v [Inventura_robobedna.xlsx](Inventura_robobedna.xlsx), list **Nákup**. Ten se počítá z listu Seznam,
takže po nákupu stačí v Seznamu přepnout stav na „Máme“.

## Dratek.cz

| Pro | Položka | Ks | Cena/ks | Celkem | Odkaz |
|---|---|---:|---:|---:|---|
| Rover | ESP32-S3 N16R8 vývojový modul (lišty nepřipájené) | 1 | 279 Kč | 279 Kč | [dratek 180247](https://dratek.cz/arduino-platforma/180247-esp32-s3-n16r8-vyvojovy-modul-s-wifi-a-ble-5.0-nespajeny-s-pinovou-listou-v-baleni.html) |
| Oba | Arduino Uno R3 klon CH340 (1× rover, 1× zavlažování) | 2 | 177 Kč | 354 Kč | [dratek 1258](https://dratek.cz/arduino-platforma/1258-eses-klon-arduino-uno-r3-ch340.html) |
| Zavlažování | H-můstek BTS7960B 43 A | 2 | 197 Kč | 394 Kč | [dratek 1647](https://dratek.cz/arduino-platforma/1647-bts7960b-h-mustek-dc-43a.html) |
| Rover | Motor 25GA-370 12 V 130 RPM s převodovkou | 4 | 139 Kč | 556 Kč | [dratek 123005](https://dratek.cz/arduino/123005-motor-jga25-370-12v-130rpm-s-prevodovkou.html) |
| Rover | Kolo 65 mm | 4 | 78 Kč | 312 Kč | [dratek 180221](https://dratek.cz/arduino-platforma/180221-stylove-kolo-65-mm-modry-disk-s-12-paprsky.html) |
| Rover | Náboj kola na hřídel 4 mm | 4 | 45 Kč | 180 Kč | [dratek 180251](https://dratek.cz/arduino-platforma/180251-naboj-kola-bronzovy-se-sroubem-4mm.html) |
| Rover | L-držák motoru 25GA-370 | 4 | 58 Kč | 232 Kč | [dratek 180240](https://dratek.cz/arduino-platforma/180240-l-drzak-pro-25mm-dc-motor-s-prevodovkou-25ga-370-hlinikovy-tloustka-3-mm.html) |
| Oba | Power modul USB-C PD (nastavit 12 V; 1× rover, 1× zavlažování) | 2 | 32 Kč | 64 Kč | [dratek 232511](https://dratek.cz/arduino-platforma/232511-power-modul-usb-c-pd-s-nastavitelnym-napetim-a-prepinacem.html) |
| Rover | Sada fotorezistorů 70 ks (obsahuje GL5549) | 1 | 269 Kč | 269 Kč | [dratek 121122](https://dratek.cz/arduino/121122-sada-rezistoru-1-2w-1-1r2-1m-ohm-500-kusu-3.html) |
| Rover | Čtečka microSD karet (modul) | 1 | 24 Kč | 24 Kč | [dratek 993](https://dratek.cz/arduino/993-ctecka-microsd-karet.html) |
| Rover | USB čtečka microSD (do notebooku) | 1 | 12 Kč | 12 Kč | [dratek 1364](https://dratek.cz/arduino-platforma/1364-usb-2.0-micro-sd-ctecka-pametovych-karet.html) |
| Rover | Převodník logických úrovní 3,3 V ↔ 5 V, 4 kanály (pro BMP280; připájet lišty) | 1 | 14 Kč | 14 Kč | [dratek 1481](https://dratek.cz/arduino-platforma/1481-iic-i2c-5v-na-3.3v-obousmerny-prevodnik-logicke-urovne.html) |
| Zavlažování | Mini čerpadlo (máme 3, potřeba 4) | 1 | 33 Kč | 33 Kč | [dratek 1271](https://dratek.cz/arduino-platforma/1271-eses-mini-cerpadlo.html) |
| Zavlažování | DRV8825 driver krokového motoru (1 + 1 záloha) | 2 | 93 Kč | 186 Kč | [dratek 1025](https://dratek.cz/arduino/1025-ramps1.4-drv8825-driver-pro-krokove-motory.html) |
| Oba | Dupont kabely M-F 40× 10 cm | 1 | 32 Kč | 32 Kč | [dratek 1560](https://dratek.cz/arduino-platforma/1560-10cm-dupont-m-f-kabely-barevne-40-zil-samec-samice.html) |
| Oba | Dupont kabely M-M 40× 10 cm | 1 | 34 Kč | 34 Kč | [dratek 1562](https://dratek.cz/arduino/1562-10cm-dupont-m-m-kabely-barevne-40-zil-samec-samec.html) |
| | **Celkem** | | | **2 975 Kč** | |

Poznámky:

- **BTS7960B:** potřebujeme 4 kusy celkem. 2 kusy z nákupu 2025 už leží v „druhé
  krabici“ a dostane je rover, takže kupujeme jen 2 pro zavlažování.
- **Motory:** v druhé krabici jsou 4× 25GA-370 **400 RPM** (nákup 2025). Kdyby se
  šetřilo, dají se použít místo 130 RPM. Budou rychlejší a slabší.
- **Kola:** odkaz na kolo i náboj je z Dratku, ale nemáme ověřené, že kolo na náboj
  pasuje. Před objednáním zkontrolovat. Staré kola z TT motorů na hřídel 4 mm nepasují.
- **L-držák:** ověřit, jestli je cena za kus, nebo za pár.
- **Fotorezistor:** Dratek prodává GL5549 jen v sadě. Pokud seženete samotný kus jinde,
  vyjde to levněji.
- **L298N** a **ESP8266** už **nekupovat**, protože je nahradily BTS7960B a ESP32-S3.

## Koupit jinde (bez odkazu)

- **microSD karta** do 32 GB (FAT32). Dratek ji nemá.
- **2× kabel USB-C – USB-C s podporou PD**, pokud je nemá Jirka (powerbanka → modul PD).

## Zajistí Jirka (nekupujeme my)

- 3 powerbanky. Dvě musí umět **USB-C PD 12 V** (motory roveru a zavlažování), třetí stačí 5 V (elektronika roveru).
- Síťový adaptér ani laboratorní zdroj se nepoužívá.

## Ověřit fyzicky

Nepájivá pole (2×), USB kabely k Uno a ESP32-S3, magnet na test Hallova senzoru,
ložiska + spojka + dřevěná deska k šroubovici, napájení 9 V pro osciloskop, tavná
pistole, fólie / kryt roveru. Návody s nimi počítají, ale v inventuře nejsou.
