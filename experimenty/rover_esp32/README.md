# Rover ESP32-S3: vzorový program a simulace (jen pro EMMC)

> **Účastníkům nedávat.** Program pro ESP32-S3 si píšou sami podle kapitoly Ovládání v návodu.
> Tohle je záložní řešení pro případ, že by to nestihli, a pomůcka pro EMMC na vyzkoušení ovladačů.

| Soubor | Co to je |
|---|---|
| `rover_esp32/rover_esp32.ino` | Program pro ESP32-S3 (Arduino IDE i PlatformIO) |
| `platformio.ini` | Překlad: `pio run -e rover` (skutečný rover), `pio run -e sim` (simulace) |
| `diagram.json`, `libraries.txt`, `wokwi.toml` | Simulace ve Wokwi: ESP32-S3 a 4 LED místo motorů |
| `most/most.exe` | Most mezi MQTT serverem EMMC a veřejným serverem, aby simulace šla řídit fyzickým ovladačem |

## Co program dělá

- Připojí se k WiFi a k MQTT serveru **10.20.0.11:1883** (jméno a heslo jsou zatím vymyšlené, `TODO` v kódu).
- Témata podle návodu:
  - `rover/cmd`: přijímá `FORWARD` / `BACKWARD` / `LEFT` / `RIGHT` / `STOP`;
  - `rover/online`: `online`, nebo `offline` jako poslední vůle;
  - `rover/state`: posílá se po každé změně a navíc každých 5 s.
- H-můstky podle návodu (tab. 1):
  - levý BTS7960B řídí oba levé motory: GPIO4 = RPWM, GPIO5 = LPWM;
  - pravý BTS7960B řídí oba pravé motory: GPIO6 = RPWM, GPIO7 = LPWM;
  - LEFT = levá strana dozadu a pravá dopředu, RIGHT obráceně.
- Ochrana powerbanky:
  - PWM 20 kHz;
  - strop střídy 70 % pro jízdu rovně, 60 % pro otáčení;
  - rozjezd a změna směru po rampě 250 ms přes nulu.
- Bezpečnost: rover zastaví, když 1 s nepřijde příkaz nebo když se přeruší WiFi či MQTT.
- V konstantách nahoře se dá ladit `MAX_DUTY_PCT`, `TURN_DUTY_PCT` a `RAMP_MS`. Pokud rover při plné střídě shazuje
  powerbanku, snižte `MAX_DUTY_PCT`.

Nahrání do skutečného ESP32-S3:
1. V Arduino IDE otevřete `rover_esp32/rover_esp32.ino`.
2. Zvolte desku „ESP32S3 Dev Module“ (jádro esp32 3.x) a doinstalujte knihovnu **PubSubClient**.
3. Nahrajte přes USB-C označený COM.

Na začátku souboru musí být `SIMULACE 0`.

## Nahrání do skutečného ESP32-S3

1. WiFi údaje dejte do souboru `rover_esp32/wifi_local.h`. Soubor není v gitu (repozitář je veřejný):
   ```c
   #define CFG_WIFI_SSID "nazev site"
   #define CFG_WIFI_PASS "heslo"
   ```
2. Připojte desku přes USB-C port označený **USB** (ne UART) a nahrajte program:
   `platformio run -e rover -t upload`. V Arduino IDE zvolte ESP32S3 Dev Module a „USB CDC On Boot: Enabled“.
3. U nové desky s továrním programem se nahrávání napoprvé nepřipojí („No serial data received“). Podržte **BOOT**,
   stiskněte a pusťte **RESET**, pusťte BOOT a nahrajte znovu. Po nahrání stiskněte RESET.
4. Kontrola: `platformio device monitor` (115200 Bd) vypíše připojení k WiFi a MQTT. Na serveru se objeví
   `rover/online` = `online` a `rover/state` = `STOP`.

## Simulace bez hardwaru (Wokwi)

Wokwi simuluje ESP32-S3 v prohlížeči. Místo motorů svítí 4 LED, jejich jas odpovídá střídě PWM:

| LED | Pin | Význam |
|---|---|---|
| zelená „L vpřed“ | GPIO4 | levý můstek RPWM: levé motory vpřed |
| červená „L vzad“ | GPIO5 | levý můstek LPWM: levé motory vzad |
| zelená „P vpřed“ | GPIO6 | pravý můstek RPWM: pravé motory vpřed |
| červená „P vzad“ | GPIO7 | pravý můstek LPWM: pravé motory vzad |

Simulace na wokwi.com se dostane jen na internet, ne do místní sítě s MQTT serverem 10.20.0.11. Wokwi to umí
jen v placeném tarifu (Private Gateway). Proto se simulace připojí na veřejný server `broker.hivemq.com`
s tématy `emmc-sim/rover/…`. **Most** na počítači v místní síti přeposílá zprávy mezi tímto serverem a serverem EMMC.
Ovladače tak zůstávají připojené normálně na 10.20.0.11 a simulace se pro ně chová jako skutečný rover:

```
OvladacRoveru.exe / skafandr ── 10.20.0.11 (rover/…) ── most.exe ── broker.hivemq.com (emmc-sim/rover/…) ── Wokwi
```

### Postup

1. Otevřete https://wokwi.com/projects/new/esp32-s3. Přihlášení není potřeba.
2. Do záložky **sketch.ino** vložte celý `rover_esp32/rover_esp32.ino` a na začátku nastavte `#define SIMULACE 1`.
   Řádek `#ifndef SIMULACE` přepíše `#define SIMULACE 0`, takže stačí změnit `0` na `1`.
3. Do záložky **diagram.json** vložte obsah `diagram.json`.
4. V záložce **Library Manager** klikněte na **+**, vyhledejte **PubSubClient** a přidejte ho.
5. Na počítači v síti EMMC spusťte `most/most.exe`. Výchozí nastavení míří na 10.20.0.11, jméno `rover`, heslo `Mars-2026`.
   Jiné hodnoty se zadávají parametry, třeba `most.exe -user jmeno -pass heslo` (`most.exe -h` vypíše všechny).
6. Ve Wokwi spusťte simulaci (zelené tlačítko). V sériové konzoli se objeví `WiFi: pripojeno` a `MQTT: … OK`
   a most vypíše `rover -> rover/online = "online"`.
7. Spusťte `OvladacRoveru.exe` (nebo ovladač ve skafandru), převezměte velení a řiďte. LED se plynule rozsvítí
   podle směru a po puštění tlačítka zhasnou.

Projekt ve Wokwi můžete uložit pod svým účtem (Save), ať se kód nemusí vkládat znovu.

### Poznámky

- Na veřejném serveru se témata `emmc-sim/rover/…` dají číst i psát odkudkoli. Pro jistotu si v kódu (`PREFIX`
  ve větvi `SIMULACE`) i u mostu (`-sim-prefix`) nastavte stejný vlastní název.
- Wokwi musí běžet zhruba reálnou rychlostí (ukazatel vpravo nahoře u simulace má být kolem 100 %). Při zpomalení,
  třeba když je karta na pozadí, posílá simulované ESP32 ping serveru pozdě a server ho odpojí. Rover pak
  podle pravidel zastaví a do pár sekund se připojí znovu.
- Ve VS Code s rozšířením Wokwi jde simulovat i lokálně přeložený firmware (`pio run -e sim`, pak `wokwi.toml`).
  Rozšíření ale vyžaduje licenci Wokwi.

### Vyzkoušeno

- Překlad obou variant v PlatformIO (jádro esp32 3.x).
- Simulace na wokwi.com: připojení k WiFi a MQTT. Příkazy FORWARD, LEFT a STOP prošly řetězcem
  ovladač → zkušební místní server → most → broker.hivemq.com → Wokwi a stav se vrátil zpět do ovladače.
- Při zpomalené simulaci v testovacím prohlížeči se spojení občas obnovovalo (viz poznámka výše).
- Skutečné ESP32-S3 (bez motorů) na WiFi „EM Simulace“ a serveru 10.20.0.11: hlásí se jako
  `rover/online` = online, příkazy FORWARD, LEFT, RIGHT a STOP provede a stav vrátí do ~0,1 s.
  Bez `WiFi.setSleep(false)` chodily příkazy se zpožděním 2–3 s.
- Když byla deska v USB a nikdo nečetl sériový výpis, program se při každém výpisu zastavil. Příkazy se pak
  nahromadily a provedly najednou se zpožděním desítek sekund, takže to vypadalo, že si rover příkazy vymýšlí.
  Řeší to `Serial.setTxTimeoutMs(0)` v `setup()`.
- S připojenými H-můstky a motory zatím vyzkoušené není.
