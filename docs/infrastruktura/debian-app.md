# Langara – aplikační server

## K čemu slouží

Langara je aplikační server (Debian 12, TurnKey Linux), virtuální stroj **102** na [Proxmoxu](proxmox.md). Všechny aplikace na něm běží v **Dockeru**. Každá má svoji složku s `docker-compose.yml` v `/root/…` a po restartu serveru se spustí sama.

## Přístup

| Co | Hodnota |
|---|---|
| Adresa | `10.20.0.11` |
| SSH | `ssh root@10.20.0.11` |
| Webmin (správa přes web) | <https://10.20.0.11:12321> |
| Proxmox | VM 102, 4 CPU, 8 GB RAM, disk 256 GB, start po zapnutí: ano |

## Aplikace

| Aplikace | Složka | Port | Web | K čemu |
|---|---|---|---|---|
| **Velitelství skafandrů** – MQTT broker (Mosquitto 2.0.20) | `/root/skafandry/pocitac/velitelstvi` | `1883` (MQTT), `9001` (WebSocket) | – | komunikace skafandrů, roveru a ovladačů; z něj bere data [Grafana](helios.md) |
| **Velitelství skafandrů** – webové rozhraní (nginx) | tamtéž | `8080` | <http://10.20.0.11:8080> | přehled a ovládání skafandrů, scénáře poruch, alarmy, OTA aktualizace firmware |
| **ISSEM** – simulační systém s chatem (simuchat-flask) | `/root/simuchat-flask` | `8000` | `chat.emmc` | chat, dokumentace, ECLSS, poplachy, viz [níže](#issem) |
| **Kamery – živý obraz** (go2rtc + nginx) | `/root/kamery` | `8090` (web), `8555` (WebRTC) | `kamery.emmc` | dvě kamery naživo s přepínáním kvality, viz [níže](#kamery-zivy-obraz) |
| ~~Kamery – ZoneMinder~~ (**zastaveno**) | `/root/zoneminder` | (`80`) | – | starý záznam kamer, vypnutý 7. 12. 2026, data zůstala v `/root/zoneminder/zm` |
| **Soubory** (Filebrowser) | `/root/filebrowser` | `8087` | `files.emmc` | sdílené složky z Centauri přes web |
| **Hlas** (Mumble server) | `/root/mumble` | `64738` (TCP i UDP) | – | hlasové spojení (klient Mumble) |

Weby `*.emmc` vedou přes [Novu](nova.md). Zdrojové kódy jsou v repozitářích `expedicemars/skafandry` a `expedicemars/simuchat-flask`.

### MQTT broker

- Broker pouští klienty **bez hesla** (`allow_anonymous true`). Kdokoli v síti může číst i posílat zprávy.
- Konfigurace: `/root/skafandry/pocitac/velitelstvi/mosquitto/mosquitto.conf`.
- Hlavní témata (firmware skafandrů 0.6):

| Téma | Obsah |
|---|---|
| `skafandr/<id>/pocitac/stav` | stav počítače skafandru (JSON: hodnoty, EVA, alarm, zásoby) |
| `skafandr/<id>/pocitac/info`, `…/online` | popis hodnot a mezí, online/offline |
| `skafandr/<id>/helmet/…` | helma: telemetrie, světla, ventilátory, tlačítka, hlas |
| `rover/cmd`, `rover/state`, `rover/online` | rover (viz návod Rover) |
| `rover/control/<ovladač>/online`, `rover/control/active` | ovladače roveru a který právě ovládá |
| `mise/skafandr/<id>/…` | **starý formát** (firmware 0.4), už se neposílá, zůstaly jen uložené zprávy |

Popis protokolu je v repozitáři skafandrů: `dokumentace/mqtt-protokol.md`.

### ISSEM

ISSEM (integrovaný simulační systém) nahradil na EM26 původně oddělené nástroje, včetně ECLSS z původní aplikace v Javě. Běží v Dockeru ve složce `/root/simuchat-flask`.

| Modul pro posádku | K čemu |
|---|---|
| M1 Dokumentace | dokumenty pro posádku |
| M2 Chat | chat s EMMC |
| M3 Blízká tělesa | asteroidy |
| M4 ECLSS | telemetrie podpory života a terminál pro opravy, příkazy viz [Poplachy a EVA](../provoz/poplachy-eva.md#eclss) |
| M5 Soubory | sdílené složky (`files.emmc`) |

- **Orgové** se přihlásí na <http://chat.emmc/admin>: vyberou jméno a zadají heslo orgů (zná ho správce). V adminu jsou moduly *Grafana*, *Kamery*, *Admin sekce* a *Soubory*. Admin sekce sama vyvolává poruchy (asi 3 za hodinu) a jde v ní zadávat ruční poruchy.
- Moduly jde zapínat a vypínat. Na malou simulaci stačí Chat, Soubory a Dokumentace.
- Konfigurace z EM26: `port: 8000`, `prodleva: 60`, `last_n: 200`, `zobrazaovani_pripojeni_adminu: true`.

### Mumble (hlas)

- Server `10.20.0.11:64738`. Skafandry i základna musí být ve stejném kanálu **EVA**.
- Na noteboocích EMMC a posádky se používá `MumblePortable`. Nainstaluj ho **před simulací** (na EM26 se instaloval až během poplachu).
- Na základně se klient pouští na PC se sluchátky, hlasitost jednotlivých skafandrů jde zvýšit pravým tlačítkem na uživatele.

### Soubory (Filebrowser)

Filebrowser zobrazuje tři sdílené složky z [Centauri](ad-server.md) (připojené přes SMB jako uživatel `velitelstvi`):

| Ve Filebrowseru | Sdílená složka na Centauri |
|---|---|
| `EMMC` | `\\centauri\EMMC` |
| `posadka` | `\\centauri\posadka` |
| `programy` | `\\centauri\programy` |

Když Centauri neběží, složky ve Filebrowseru jsou prázdné nebo hlásí chybu.

### Kamery – živý obraz

Jednoduchý web, který ukazuje obě kamery vedle sebe. Nahradil ZoneMinder, který blbnul. ZoneMinder je od 7. 12. 2026 zastavený (`docker compose down`), jeho data a nastavení zůstala v `/root/zoneminder/zm`. Znovu by se spustil `cd /root/zoneminder && docker compose up -d`.

- Adresa: <http://kamery.emmc> (přes [Novu](nova.md)), přímo <http://10.20.0.11:8090>. U každé kamery jde přepnout kvalita, nahoře pro obě najednou.
- `go2rtc` bere RTSP z kamer a posílá ho do prohlížeče (WebRTC, když to nejde, tak MSE přes WebSocket). Ke kameře se připojí, jen když se někdo dívá. Jeho API (`127.0.0.1:1984`) je dostupné jen na Langaře.
- `nginx` na portu `8090` servíruje stránku a ven pouští jen video (`/api/ws`). Seznam kamer s hesly (`/api/streams`) je zvenku zablokovaný.
- Přihlášení ke kamerám je v `/root/kamery/.env` (čte jen root).
- Kopie konfigurace (bez hesla) a postup postavení od nuly: `konfigurace/langara/kamery` v tomto repozitáři.

| Kamera | Adresa |
|---|---|
| Kamera (sprcha) | `10.30.0.114` |
| Kamera – bio | `10.30.0.116` |

Obě kamery jsou Uniview IPC312SR a mají stejně nastavené 3 streamy (H.264, 25 fps):

| Tlačítko | Stream | Rozlišení |
|---|---|---|
| **HD** | `video1` | 1280×720 |
| **SD** (výchozí) | `video2` | 720×576 |
| **Nízká** | `video3` | 352×288 |

- Streamy se nastavují ve webu kamery (`http://10.30.0.114`, `http://10.30.0.116`). Když se tam změní (jiný počet nebo rozlišení), je potřeba upravit i `go2rtc.yaml` a `web/index.html`.
- Jaké streamy kamera právě nabízí, zjistíš na Langaře: `curl -s "http://127.0.0.1:1984/api/onvif?src=onvif://admin:HESLO@10.30.0.116"`.
- Seznam kamer a kvalit na stránce je v `web/index.html` (proměnná `CAMS`), adresy streamů v `go2rtc.yaml`. Názvy streamů v obou souborech se musí shodovat.
- Prohlížeč streamy přehraje bez překódování.

**Když nejde obraz:**

1. Kamera odpovídá? `ping 10.30.0.114` (nebo `.116`).
2. `cd /root/kamery && docker compose logs --tail 50 go2rtc`
    - `401` = špatné heslo v `.env`,
    - `i/o timeout` = kamera je vypnutá nebo nedostupná po síti.
3. Restart: `cd /root/kamery && docker compose restart`.

Na stránce se chyba ukáže přímo v okně kamery (např. `dial tcp 10.30.0.116:554: i/o timeout`).

**Přístup přes Novu:** `kamery.emmc` i `kamery.emmc.krausj.cz` vedou na [Nově](nova.md) na `10.20.0.11:8090`. Přes Novu jde video přes WebSocket (MSE), protože WebRTC potřebuje přímý přístup na Langaru `:8555`. Zpoždění je pak o něco větší, ale funguje to i zvenku. go2rtc má kvůli tomu vypnutou kontrolu původu stránky (`origin: "*"`), jinak by video pod jménem z Novy nešlo.

## Běžné úkony

Všechno přes SSH na Langaru (`ssh root@10.20.0.11`):

```bash
docker ps                                # co běží
cd /root/<aplikace> && docker compose restart   # restart jedné aplikace
cd /root/<aplikace> && docker compose logs --tail 50   # proč nejde
```

`<aplikace>` je `filebrowser`, `kamery`, `mumble`, `simuchat-flask`, nebo `skafandry/pocitac/velitelstvi`.

Co právě chodí přes MQTT:

```bash
mosquitto_sub -h 10.20.0.11 -t 'skafandr/#' -t 'rover/#' -v
```

## Známé problémy

- MQTT broker nemá heslo.
- Kamery se nenahrávají. ZoneMinder, který nahrával, je zastavený a nový web ukazuje jen živý obraz.
- Filebrowser používá obraz `latest`, takže se při novém stažení můžou nečekaně aktualizovat.
- Testovací ovladač roveru (`experimenty/ovladac`) má zatím smyšlenou adresu MQTT serveru (`192.168.50.10`). Skutečný je `10.20.0.11:1883`.
- ISSEM (EM26): Grafana a Soubory v adminu nefungovaly spolehlivě a po přihlášení do `/admin` nešlo přepnout do ostatních částí.
- ISSEM (EM26): dokud běží poplach, posádka nemá přístup k ECLSS a nemůže opravit poruchy.
