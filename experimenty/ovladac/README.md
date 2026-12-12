# Ovladač roveru (testovací, pro základnu)

`OvladacRoveru.exe` je program pro Windows, který nic nevyžaduje. Stačí ho zkopírovat na notebook do složky „Rover“ a spustit.
Připojí se k MQTT serveru a v prohlížeči otevře ovládací okno (http://127.0.0.1:8765).
Černé okno programu musí zůstat otevřené.

## Nastavení

Při prvním spuštění se vedle programu vytvoří `ovladac.json`. Do něj se zapíše adresa, port, jméno a heslo
MQTT serveru:

```json
{
  "broker": "10.20.0.11",
  "port": 1883,
  "user": "rover",
  "password": "Mars-2026",
  "id": "zakladna",
  "name": "Základna (testovací ovladač)",
  "prefix": "rover",
  "repeat_ms": 200,
  "http_port": 8765,
  "open_browser": true
}
```

Starší verze zapisovala do `ovladac.json` vymyšlenou adresu `192.168.50.10`. Nová verze ji při spuštění
sama přepíše na `10.20.0.11`. Jinou adresu, kterou do souboru zapíšete sami, nechá beze změny.

Hodnoty jsou zatím vymyšlené. Skutečné se musí změnit i v návodu (`zdroje/rover.py`, kapitola Ovládání).

## MQTT zprávy

| Téma | Kdo posílá | Obsah |
|---|---|---|
| `rover/cmd` | aktivní ovladač | `FORWARD`, `BACKWARD`, `LEFT`, `RIGHT`, `STOP` (QoS 0, bez retain) |
| `rover/online` | rover | `online` / `offline` (retained, `offline` jako poslední vůle) |
| `rover/state` | rover | co rover dělá, stejná slova jako příkazy (retained) |
| `rover/control/active` | ovladač | id ovladače, který řídí (retained). Prázdná zpráva znamená, že nikdo neřídí |
| `rover/control/<id>/online` | ovladač | `online` / `offline` (retained, poslední vůle) |

Pravidla pro ovladače, tedy i pro ty ve skafandrech:
- Řídí jen ovladač, jehož `id` je v `rover/control/active`. Ostatní jsou v pohotovosti a ukazují tlačítko
  „Převzít velení“.
- Převzetí velení: pošle se `STOP` do `rover/cmd` a potom vlastní `id` do `rover/control/active` (retained, QoS 1).
  Ostatní ovladače to uvidí a přejdou do pohotovosti.
- Držený příkaz se posílá znovu každých 200 ms. Po puštění tlačítka se pošle `STOP` (3×).
- Rover sám zastaví, když 1 s nedostane žádný příkaz. Ovladač, který spadne, tedy rover nerozjede.
- `id` ovladačů: `zakladna`, `skafandr1`, `skafandr2`.

Program pro ESP32-S3 si účastníci píšou sami. V návodu mají jen témata `rover/cmd`, `rover/online` a `rover/state`.

## Sestavení

```bash
./build.sh      # Go 1.22+, vytvoří OvladacRoveru.exe (Windows) a ovladac-linux
```

Zdroj je v `main.go` (MQTT a lokální server) a `web/index.html` (rozhraní, vkládá se do exe).

Ovladač byl vyzkoušený na zkušebním MQTT serveru se simulovaným roverem:
- převzetí a předání velení mezi dvěma ovladači;
- opakování a zastavení příkazu;
- poslední vůle po vypnutí.

Se skutečným roverem a serverem na základně zatím vyzkoušený není.
