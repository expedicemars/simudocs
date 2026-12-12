# Experimenty – Rover a Automatické zavlažování

| Soubor | Co to je |
|---|---|
| [Navod_Rover.pdf](Navod_Rover.pdf) ([docx](Navod_Rover.docx)) | Návod k roveru (přeložený do češtiny, ESP32-S3 + BTS7960B) |
| [Navod_Zavlazovani.pdf](Navod_Zavlazovani.pdf) ([docx](Navod_Zavlazovani.docx)) | Návod k zavlažovacímu zařízení (BTS7960B místo L298N) |
| [Inventura_robobedna.xlsx](Inventura_robobedna.xlsx) | Inventura: hlavní list **Seznam** se všemi věcmi, z něj vzorci vytažené listy Experimenty, Nákup, Robobedna, Krabička se senzory a Mimo simulaci |
| [NAKUP.md](NAKUP.md) | Nákupní seznam s odkazy na Dratek |
| [ovladac/](ovladac/README.md) | Testovací ovladač roveru pro Windows (`OvladacRoveru.exe`, MQTT) |
| [rover_esp32/](rover_esp32/README.md) | **Jen pro EMMC, účastníkům nedávat:** záložní program pro ESP32-S3 roveru a simulace ve Wokwi (s mostem na MQTT EMMC) |
| [schemata/](schemata/) | Schémata zapojení v plném rozlišení |
| [zdroje/](zdroje/README.md) | Skripty, ze kterých se návody, schémata a inventura generují (`./zdroje/build.sh`) |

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
- Fotka podvozku je jen pro inspiraci (jiná verze motorů). Zmizela věta o šroubku v náboji a poznámka o 2,5× pomalejších motorech.
- Obrázky se v textu odkazují číslem („obr. N“) místo „obrázek níže“.
- **BMP280 se připojuje přes převodník logických úrovní** (Dratek 1481, LV 3,3 V ↔ HV 5 V, SCL/SDA přes kanály 3 a 4). Je v obr. 3, v textu, v inventuře i v nákupu.
- Obr. 2 a 3 mají větší písmo. Obr. 3 je překreslený s méně křížícími se vodiči a ukazuje napájení Arduina z powerbanky 2 kabelem USB-A – USB-B.
- Rover se řídí **přes MQTT**: ze dvou skafandrů nebo testovacím ovladačem na základně (`ovladac/OvladacRoveru.exe`). Kapitola Ovládání popisuje témata a zprávy, které má rover přijímat a posílat. Webové rozhraní na iPadu zmizelo.
- H-můstek se už neporovnává s L298N (týká se i zavlažování).
- Odstraněná věta, že programy jsou v mikrokontrolérech už nahrané. Programy si nahrávají sami.
- Nová podkapitola **Modul USB-C PD – nastavení napětí** s fotkami z Dratku a nastavením přepínačů pro 12 V.
- Kapitola **Závěr**: rover má jezdit po Marsu a sbírat data. Ta se vyhodnotí v Excelu a odevzdává se **protokol v PDF nebo Wordu** s grafy jako obrázky, ne soubor Excel.

**Zavlažování**
- Z Napájení zmizela věta, že powerbanka musí podporovat USB-C PD (účastníci to nemají jak zjistit; napětí ověří multimetrem na modulu). Totéž u roveru.
- Ve schématu zapojení (obr. 11) chyběla zem čerpadla 4, je doplněná.
- H-můstek: stejné úpravy jako u roveru (bez L298N, obrázky číslem).
- Napájí ho **jedna powerbanka přes modul USB-C PD nastavený na 12 V**. Síťový adaptér ani laboratorní zdroj nebude, takže odstavec o adaptérech a červený rámeček o výběru zdroje zmizely. Logiku H-můstků napájí 5 V z Arduina, Arduino jede přes VIN. Schéma má místo „zdroj 12 V“ powerbanku s PD modulem.
- Stejná podkapitola o modulu USB-C PD jako u roveru.
- Dřevěná deska je jeden kus a už se nezmiňuje záložní DRV8825.
- Nová kapitola **Závěr**: protokol se nepíše, zařízení se má zprovoznit a odevzdává se video, jak funguje.
- Dva BTS7960B řídí **4 čerpadla nezávisle** (každý polomůstek jedno čerpadlo, záporný vodič na GND). Čerpadla na 5 V se z 12 V smí pouštět **jen přes PWM ≤ 40 %**, tj. `analogWrite(pin, 100)`, nikdy 255.
- Přibyla kapitola o Arduinu Uno, tabulka mikrokrokování DRV8825 (dřív obrázek) a tabulka zapojení pinů.
- Opravené chyby a překlepy: počet čerpadel 4 (ne 5), mikrokrokování, slouží, zelená dioda, FAULT je aktivní v log. 0. Odstraněná je poznámka o jumperu L298N, poznámky pod čarou s URL a „(vyrobili to Číňané)“.

## Před simulací je potřeba ještě

- **Znovu sestavit návody (`./zdroje/build.sh`).** Po EM26 (12/2026) jsou ve zdrojích doplněné věci, které posádce chyběly: Rover – příklad poslední vůle v `client.connect()`, `WiFi.h` místo `ESP8266WiFi.h`, tipy k nahrávání (BOOT + RST, port COM, pomalý překlad, 115200, USBasp, multimetr). Zavlažování – vzorec pro rychlost a dobu chodu krokového motoru. PDF a DOCX zatím odpovídají stavu před EM26.
- Poučení z EM26 k roveru (vadné SD moduly, nefunkční I²C, chybějící multimetr a Hallův senzor) jsou v dokumentaci v *Provoz simulace → Co zlepšit (po EM26)*.

- **Programy:** programy pro **Arduino Uno i ESP32-S3 si účastníci píšou sami** (Uno podle kapitoly 3, piny a knihovny v tabulce; ESP32-S3 podle kapitoly Ovládání, MQTT: `rover/cmd`, `rover/online`, `rover/state`, piny GPIO4–7). Program zavlažování přepsat na piny podle tabulky v návodu a omezit PWM čerpadel.
- **Doplnit skutečné údaje WiFi a jméno a heslo pro MQTT.** Adresa serveru je už skutečná (10.20.0.11:1883), zbytek je vymyšlený: v návodu (`zdroje/rover.py`, Ovládání), ve výchozím `ovladac.json` (`ovladac/main.go`), v záložním programu `rover_esp32/rover_esp32/rover_esp32.ino` a ve výchozích hodnotách mostu (`rover_esp32/most/main.go`).
- Ovladače ve skafandrech musí dodržovat stejný protokol jako testovací ovladač (viz [ovladac/README.md](ovladac/README.md)).
- Připájet lišty k ESP32-S3.
- **Ověřit na skutečném modulu USB-C PD, že 1 ON, 2 ON, 3 OFF dává 12 V.** Tabulka v návodech vychází z datasheetu čipu CH224K. Dratek tabulku nemá a různí výrobci desek ji mají zapojenou různě. Pokud to nesedí, opravit obrázek `schemata/pd_prepinace.png` a text v návodech.
- Vyřešit napájení osciloskopu 9 V, protože síťový adaptér nebude. Návod teď píše jen „napájí se napětím 9 V“.
- **Program roveru – motory v zaseknutí (stall) berou víc než 3 A, které powerbanka dá, a ta se ochranou vypne.** V programu ESP32-S3:
  - **PWM 15–20 kHz** (`ledcAttach(pin, 20000, 10)`), ne výchozích 500 Hz–1 kHz. Při nízké frekvenci omezení střídy snižuje jen průměrný proud, v každém pulzu teče plný proud zaseknutého motoru. Při 15–20 kHz proud vyhladí indukčnost vinutí (jako u buck měniče) a omezení střídy sníží i špičkový proud z 12 V.
  - **Omezit maximální střídu** na 60–75 %.
  - **Plynulý rozjezd:** PWM zvyšovat po rampě 200–300 ms při každém rozjezdu i změně směru. Nikdy neskákat z 0 na plný výkon ani přímo z dopředu na dozadu (otáčení na místě jako tank je na proudové špičky nejhorší) – nejdřív rampou na 0, pak rampou opačným směrem.
- Doplnit do inventury změny z cloudové verze tabulky. Tahle verze vychází z exportu z 27. 11. 2026.
