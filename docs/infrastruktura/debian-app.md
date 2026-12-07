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
| **Chat** (simuchat-flask) | `/root/simuchat-flask` | `8000` | `chat.emmc` | chat posádky s velitelstvím |
| **Kamery** (ZoneMinder + MariaDB) | `/root/zoneminder` | `80` | `kamery.emmc` | záznam a sledování kamer |
| **Kamery – živý obraz** (go2rtc + nginx) | `/root/kamery` | `8090` (web), `8555` (WebRTC) | <http://10.20.0.11:8090> | dvě kamery naživo s přepínáním kvality, viz [níže](#kamery-zivy-obraz) |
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

### Soubory (Filebrowser)

Filebrowser zobrazuje tři sdílené složky z [Centauri](ad-server.md) (připojené přes SMB jako uživatel `velitelstvi`):

| Ve Filebrowseru | Sdílená složka na Centauri |
|---|---|
| `EMMC` | `\\centauri\EMMC` |
| `posadka` | `\\centauri\posadka` |
| `programy` | `\\centauri\programy` |

Když Centauri neběží, složky ve Filebrowseru jsou prázdné nebo hlásí chybu.

### Kamery – živý obraz

Jednoduchý web, který ukazuje obě kamery vedle sebe. Vznikl jako náhrada za ZoneMinder, který blbne. ZoneMinder zatím běží dál.

- Adresa: <http://10.20.0.11:8090>. U každé kamery jde přepnout kvalita, nahoře pro obě najednou.
- `go2rtc` bere RTSP z kamer a posílá ho do prohlížeče (WebRTC, když to nejde, tak MSE přes WebSocket). Ke kameře se připojí, jen když se někdo dívá.
- `nginx` na portu `8090` servíruje stránku a ven pouští jen video (`/api/ws`). Seznam kamer s hesly (`/api/streams`) je zvenku zablokovaný.
- Přihlášení ke kamerám je v `/root/kamery/.env` (čte jen root).
- Kopie konfigurace (bez hesla) a postup postavení od nuly: `konfigurace/langara/kamery` v tomto repozitáři.

| Kamera | Adresa | HD (`video1`) | SD (`video2`, výchozí) | Nízká (`video3`) |
|---|---|---|---|---|
| Kamera | `10.30.0.114` | 1280×720 | 720×576 | 352×288 |
| Kamera – bio | `10.30.0.116` | stejné cesty | | |

Všechny kvality jsou H.264, prohlížeč je přehraje bez překódování.

**Když nejde obraz:**

1. Kamera odpovídá? `ping 10.30.0.114` (nebo `.116`).
2. `cd /root/kamery && docker compose logs --tail 50 go2rtc`
    - `401` = špatné heslo v `.env`,
    - `i/o timeout` = kamera je vypnutá nebo nedostupná po síti.
3. Restart: `cd /root/kamery && docker compose restart`.

Na stránce se chyba ukáže přímo v okně kamery (např. `dial tcp 10.30.0.116:554: i/o timeout`).

**Přístup přes Novu** (jméno `video.emmc`): do `/etc/caddy/Caddyfile` na [Nově](nova.md) přidej

```
video.emmc:80 {
    reverse_proxy 10.20.0.11:8090
}
video.emmc.krausj.cz:80 {
    reverse_proxy 10.20.0.11:8090
}
```

a postupuj podle [Přidání nového webu](nova.md#pridani-noveho-webu) (DNS na Centauri, VPS). Přes Novu jde video vždy přes WebSocket (MSE), protože WebRTC by potřebovalo přímý přístup na Langaru `:8555`. Zpoždění je pak o něco větší, ale funguje to i ze sítě posádky a zvenku.

## Běžné úkony

Všechno přes SSH na Langaru (`ssh root@10.20.0.11`):

```bash
docker ps                                # co běží
cd /root/<aplikace> && docker compose restart   # restart jedné aplikace
cd /root/<aplikace> && docker compose logs --tail 50   # proč nejde
```

`<aplikace>` je `filebrowser`, `kamery`, `mumble`, `simuchat-flask`, `zoneminder`, nebo `skafandry/pocitac/velitelstvi`.

Co právě chodí přes MQTT:

```bash
mosquitto_sub -h 10.20.0.11 -t 'skafandr/#' -t 'rover/#' -v
```

## Známé problémy

- MQTT broker nemá heslo.
- ZoneMinder blbne. Pro sledování naživo používej [Kamery – živý obraz](#kamery-zivy-obraz).
- Filebrowser a ZoneMinder používají obraz `latest`, takže se při novém stažení můžou nečekaně aktualizovat.
- Testovací ovladač roveru (`experimenty/ovladac`) má zatím smyšlenou adresu MQTT serveru (`192.168.50.10`). Skutečný je `10.20.0.11:1883`.
