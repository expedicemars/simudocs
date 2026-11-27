# Experimenty – Rover a Automatické zavlažování

| Soubor | Co to je |
|---|---|
| [Navod_Rover.pdf](Navod_Rover.pdf) ([docx](Navod_Rover.docx)) | Návod k roveru (přeložený do češtiny, ESP32-S3 + BTS7960B) |
| [Navod_Zavlazovani.pdf](Navod_Zavlazovani.pdf) ([docx](Navod_Zavlazovani.docx)) | Návod k zavlažovacímu zařízení (BTS7960B místo L298N) |
| [Inventura_robobedna.xlsx](Inventura_robobedna.xlsx) | Inventura: kontrolní seznam pro experimenty, nákup, robobedna, krabička se senzory |
| [NAKUP.md](NAKUP.md) | Nákupní seznam s odkazy na Dratek |
| [schemata/](schemata/) | Schémata zapojení v plném rozlišení |

Datasheety součástek: [../datasheets-experimenty/](../datasheets-experimenty/README.md).

## Co se v návodech změnilo (11/2026)

**Oba návody**
- Nová titulní strana a obsah, jednotná sekce „Značení vodičů a obecné zásady“ a jednotný popis H-můstku BTS7960B.
- Nová schémata zapojení, ve kterých každá čára znamená jeden vodič.
- L298N nahradil modul **BTS7960B** (1 H-můstek na modul, 6–27 V, logika 3,3–5 V).

**Rover**
- Přeložený ze slovenštiny do češtiny a stylisticky učesaný.
- ESP8266 nahradil **ESP32-S3 N16R8**. Je v něm nový obrázek rozložení pinů, logika 3,3 V a deska „ESP32S3 Dev Module“.
- Pohon tvoří **4× motor 25GA-370 12 V** a 2× BTS7960B (každý řídí jednu stranu, zatáčí se jako tank). Napájí ho powerbanka s **USB-C PD** přes modul nastavený na 12 V. Elektroniku napájí druhá powerbanka.
- BMP180 nahradil **BMP280** (fialový modul, **napájení 3,3 V**). Popis všech senzorů je upravený podle skutečného zapojení (piny, pull-up rezistory).
- Fotka podvozku je označená jako starší prototyp.

**Zavlažování**
- Napájí ho **jediný zdroj 12 V** a 5V adaptér vypadl. Logiku H-můstků napájí 5 V z Arduina, Arduino jede přes VIN.
- Dva BTS7960B řídí **4 čerpadla nezávisle** (každý polomůstek jedno čerpadlo, záporný vodič na GND). Čerpadla na 5 V se z 12 V smí pouštět **jen přes PWM ≤ 40 %**, tj. `analogWrite(pin, 100)`, nikdy 255.
- Přibyla kapitola o Arduinu Uno, tabulka mikrokrokování DRV8825 (dřív obrázek) a tabulka zapojení pinů.
- Opravené chyby a překlepy: počet čerpadel 4 (ne 5), mikrokrokování, slouží, zelená dioda, FAULT je aktivní v log. 0. Odstraněná je poznámka o jumperu L298N, poznámky pod čarou s URL a „(vyrobili to Číňané)“.

## Před simulací je potřeba ještě

- **Programy:** program pro Uno v roveru přepnout na knihovnu BMP280 (Adafruit_BMP280). Program pro **ESP32-S3 je potřeba napsat** (WiFi AP „ExpediceMarsRover“, 192.168.4.1, piny GPIO4–7). Program zavlažování přepsat na piny podle tabulky v návodu a omezit PWM čerpadel.
- Připájet lišty k ESP32-S3.
- Ověřit voltmetrem 12 V z modulu USB-C PD. Při zaseknutí motorů se powerbanka může ochranou vypnout.
- Doplnit do inventury změny z cloudové verze tabulky. Tahle verze vychází z exportu z 27. 11. 2026.
