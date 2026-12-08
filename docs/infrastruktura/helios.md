# Helios – Grafana a monitoring

Helios je virtuální stroj s **Grafanou**. Grafana ukazuje dvě věci:

- **posádce** data ze skafandrů a dalších senzorů během simulované mise,
- **správcům** stav ostrovní sítě: které stroje odpovídají, vytížení serveru a provoz MQTT.

Data ze skafandrů, roveru a senzorů bere helios ze **stávajícího MQTT brokeru na 10.20.0.11**. Helios žádný vlastní broker nemá.

## Přístup

| Co | Adresa |
|---|---|
| Grafana (web) | <http://10.20.0.17/> (jméno `helios.emmc` zatím nemá DNS záznam na centauri) |
| SSH | `ssh jirka@10.20.0.17` (klíč *codex-monitoring*), dál `sudo` |
| MQTT broker, ze kterého se čte | `10.20.0.11:1883` (není na heliosu) |

**Přihlašovací údaje** jsou na heliosu v souboru `/root/monitoring-credentials.env`. Vypíšeš je takto:

```bash
ssh jirka@10.20.0.17 sudo cat /root/monitoring-credentials.env
```

| Účet | K čemu | Proměnná v souboru |
|---|---|---|
| Grafana `admin` | správa Grafany, vidí všechno | `GRAFANA_ADMIN_PASS` |
| Grafana `posadka` | posádka, jen čtení dashboardů mise | `GRAFANA_POSADKA_PASS` |
| InfluxDB `admin` | databáze dat (jen přes SSH tunel, viz níže) | `INFLUX_ADMIN_PASS` |
| InfluxDB token | Telegraf a Grafana | `INFLUX_TOKEN` |

!!! warning "Hesla nepiš sem"
    Hesla patří jen do souboru na serveru. Když nějaké změníš, uprav ho i v tomto souboru.

## Jak to funguje

```mermaid
flowchart LR
    SK[Skafandry] -- MQTT --> M[MQTT broker<br/>10.20.0.11:1883]
    R[Rover a ovladače] -- MQTT --> M
    S[Senzory experimentů] -- MQTT --> M
    subgraph HEL[helios 10.20.0.17]
        T[Telegraf] --> I[(InfluxDB)]
        PB[blackbox_exporter<br/>ping / TCP / HTTP] --> P[(Prometheus)]
        NE[node_exporter] --> P
        I --> G[Grafana :80]
        P --> G
    end
    M --> T
    G --> POS[Posádka]
    G --> ADM[Správci]
```

| Služba | K čemu | Poslouchá na | Konfigurace |
|---|---|---|---|
| Grafana 13 | web s dashboardy | `0.0.0.0:80` | `/etc/grafana/grafana.ini`, `/etc/grafana/provisioning/` |
| Telegraf | odebírá zprávy z brokeru a ukládá je do InfluxDB | – | `/etc/telegraf/telegraf.conf`, adresa brokeru v `/etc/default/telegraf` |
| InfluxDB 2 | databáze dat ze skafandrů a senzorů (bucket `senzory`) | `127.0.0.1:8086` | `/etc/influxdb/config.toml` |
| Prometheus | databáze metrik sítě a serveru (90 dní) | `127.0.0.1:9090` | `/etc/prometheus/prometheus.yml` |
| blackbox_exporter | pingá stroje, zkouší porty a weby | `127.0.0.1:9115` | `/etc/prometheus/blackbox.yml` |
| node_exporter | CPU, RAM, disk a síť heliosu | `127.0.0.1:9100` | `/etc/default/prometheus-node-exporter` |

Zvenku jsou dostupné jen Grafana (80) a SSH (22). Ostatní služby poslouchají jen na heliosu.

## Dashboardy

| Složka | Dashboard | Kdo ho vidí | Co ukazuje |
|---|---|---|---|
| Mise – posádka | **Přehled mise** (domovská stránka) | všichni | spojení skafandrů a roveru, pro každý skafandr hodnoty s barevnými mezemi, stav EVA, alarm, jak dlouho vydrží zásoby, grafy |
| Mise – posádka | **Experimenty – senzory** | všichni | další senzory poslané do `senzory/…` (habitat, skleník, experimenty) |
| Správa sítě | **Ostrovní síť – dostupnost** | admin | které stroje a služby odpovídají, odezva, % dostupnosti |
| Správa sítě | **MQTT broker a toky dat** | admin | připojení klienti, zprávy za sekundu, kdy naposledy poslal data který skafandr nebo senzor |
| Správa sítě | **Server – detail (Node Exporter)** | admin | CPU, RAM, disk, síť heliosu (a dalších strojů, když se přidají) |

Uživatel `posadka` má roli *Viewer* a složku **Správa sítě** vůbec nevidí.

Barvy hodnot skafandru odpovídají mezím, které skafandr posílá v `skafandr/<id>/pocitac/info`: zelená je v pořádku, oranžová varování, červená kritická. Když se meze ve firmwaru změní, uprav je v `konfigurace/helios/gen_dashboards.py` (seznam `HODNOTY`).

Dashboardy se načítají ze souborů v `/var/lib/grafana/dashboards/{posadka,sit}/`. Jdou upravovat i přímo v Grafaně, ale **Uložit** v Grafaně změnu do souboru nezapíše. Trvalou změnu udělej takto: *Export → JSON*, přepiš tím soubor na serveru a restartuj Grafanu (`systemctl restart grafana-server`). Zdroj dashboardů je taky v repozitáři, ve složce `konfigurace/helios/`.

## Co se z MQTT ukládá

| Téma | Obsah | Kam se uloží (InfluxDB, bucket `senzory`) |
|---|---|---|
| `skafandr/<id>/pocitac/stav` | JSON zhruba 1× za sekundu (firmware 0.6) | měření `skafandr`, tag `id`; pole `h_*` (kyslík, CO₂, tlak, tep…), `zbyva_s_*`, `eva_stav`, `eva_cas_s`, `alarm_uroven`, `alarm_text`, `sit_rssi`, `uptime_s` |
| `skafandr/<id>/helmet/telemetry` | JSON z počítače v helmě | měření `helma`, tag `id`; pole `cpu_temp_c`, `load1`, `mem_avail_mb`, `wifi_dbm`, `throttled`, `uptime_s` |
| `skafandr/<id>/pocitac/online` | `1` / `0` | měření `stav`, tag `topic` |
| `rover/online`, `rover/state` | `online`/`offline`, `FORWARD`/`STOP`… | měření `stav`, tag `topic` |
| `rover/control/<ovladač>/online`, `rover/control/active` | `online`/`offline`, jméno ovladače, který rover právě řídí | měření `stav`, tag `topic` |
| `senzory/<místo>/<veličina>` | jen číslo, např. `21.5` | měření `senzory`, tagy `misto`, `velicina` |
| `senzory_json/<místo>` | např. `{"teplota": 21.5, "vlhkost": 40}` | měření `senzory_json`, tag `misto` |

Ostatní témata (`…/info`, světla a ventilátory helmy, příkazy) se neukládají. Starý formát `mise/skafandr/…` (firmware 0.4) se od 8. 12. 2026 neodebírá. Statistiky brokeru (`$SYS/broker/…`) jdou do bucketu `system`.

### Jak poslat data z nového senzoru

Experimenty a další senzory posílají na broker `10.20.0.11:1883` do tématu `senzory/<místo>/<veličina>`. Obsah zprávy je jen číslo s desetinnou tečkou. Nová místa a veličiny se v dashboardu **Experimenty – senzory** objeví samy.

- Místo a veličinu piš **malými písmeny, bez diakritiky a mezer**, např. `habitat`, `sklenik`, `teplota`, `vlhkost`, `co2`.
- Stačí posílat jednou za 5–60 s.

```bash
mosquitto_pub -h 10.20.0.11 -t senzory/habitat/teplota -m 21.5
```

Příklad pro ESP32 (Arduino, knihovna **PubSubClient**):

```cpp
client.setServer("10.20.0.11", 1883);
client.connect("esp32-habitat");
client.publish("senzory/habitat/teplota", String(t, 1).c_str());
```

## Běžné úkony

### Přidat stroj nebo službu do hlídání dostupnosti

Upravuje se jeden ze souborů v `/etc/prometheus/targets/`:

- `ping.yml` – stroje (ping),
- `tcp.yml` – služby na portu (`adresa:port`),
- `http.yml` – webová rozhraní (URL).

Prometheus změnu načte sám do 5 minut, není potřeba nic restartovat.

```yaml
- targets: ["10.20.0.16"]
  labels: { nazev: "AD + DNS" }   # tenhle název se zobrazí v Grafaně
```

Hlídané stroje odpovídají tabulce na stránce [Infrastruktura](index.md). Když přibude nový stroj, přidej ho i sem.

### Změnit MQTT broker

Adresa brokeru je v `/etc/default/telegraf` (`MQTT_BROKER=tcp://10.20.0.11:1883`). Po změně spusť `sudo systemctl restart telegraf`.

Pokud broker začne vyžadovat heslo, přidej do každého bloku `[[inputs.mqtt_consumer]]` v `/etc/telegraf/telegraf.conf` řádky `username` a `password` a restartuj Telegraf.

### Přidat uživatele Grafany

V Grafaně jako `admin`: *Administrace → Uživatelé a přístup → Uživatelé → Nový uživatel*. Pro posádku nastav roli **Viewer**.

### Podívat se do databáze (InfluxDB UI)

InfluxDB poslouchá jen na heliosu. Na svém počítači si otevři tunel a pak <http://localhost:8086> (účet `admin`):

```bash
ssh -L 8086:127.0.0.1:8086 jirka@10.20.0.17
```

Stejně se dostaneš k Prometheu, jen místo `8086` použij port `9090`.

### Smazat data (např. po testu)

```bash
sudo bash -c '. /root/monitoring-credentials.env; influx delete --host http://127.0.0.1:8086 \
  --token $INFLUX_TOKEN --org mise --bucket senzory \
  --start 2020-01-01T00:00:00Z --stop 2030-01-01T00:00:00Z --predicate "misto=\"test\""'
```

### Stav služeb a logy

```bash
systemctl status grafana-server telegraf influxdb prometheus prometheus-blackbox-exporter
journalctl -u telegraf -n 50                  # proč nejdou data z MQTT do databáze
mosquitto_sub -h 10.20.0.11 -t 'mise/#' -v    # co právě chodí přes MQTT
```

## Zálohy a aktualizace

- **Záloha** se spouští každý den ve 3:30. Skript je `/usr/local/sbin/helios-zaloha`, spouští ho cron `/etc/cron.d/helios-zaloha`.
- Zálohuje InfluxDB, databázi Grafany, celou konfiguraci a soubor s hesly do `/var/backups/monitoring/<datum>/`. Drží posledních 7 dní.
- Ručně ji spustíš příkazem `sudo helios-zaloha`.
- Záloha leží na stejném disku. Proti ztrátě celého stroje chraň helios zálohou VM v Proxmoxu.
- Obnova InfluxDB: `influx restore --host http://127.0.0.1:8086 --token … /var/backups/monitoring/<datum>/influxdb`.
- Obnova Grafany: zastav `grafana-server`, nakopíruj `grafana.db` do `/var/lib/grafana/` (vlastník `grafana`) a Grafanu zase spusť.
- **Bezpečnostní aktualizace Debianu** se instalují samy (`unattended-upgrades`).
- Grafana, InfluxDB a Telegraf se **neaktualizují samy**. Aktualizuj je ručně, mimo misi: `sudo apt update && sudo apt upgrade`.

## Instalace od nuly

Celý stav serveru jde zopakovat skripty ve složce `konfigurace/helios/` v repozitáři. Postup je v tamním `README.md`. Skript `01-install.sh` vygeneruje nová hesla, pokud ještě neexistuje `/root/monitoring-credentials.env`.

## Známé problémy a nápady

- Ze sítě posádky (`10.30.0.0/24`) jde Grafana jen přes Novu: <http://grafana.emmc> (zvenku <https://grafana.emmc.krausj.cz>, viz [Vzdálený přístup](vzdaleny-pristup.md)).
- MQTT broker na 10.20.0.11 pouští klienty **bez hesla**. Kdokoli v síti tak může posílat falešná data nebo příkazy roveru.
- Skafandry posílají data každou sekundu a InfluxDB je drží bez časového omezení (zhruba desítky MB za den). Po misi je můžeš smazat nebo nastavit bucketu `senzory` retenci.
- Grafana nemá nastavené **upozornění** (alerting), protože v ostrovní síti není kam je posílat (e-mail, chat). Dá se doplnit, až bude kanál.
- **OPNsense** a **Proxmox** se zatím jen pingají. Podrobné metriky by šly přidat:
    - OPNsense: plugin *os-node_exporter*, pak přidat `10.20.0.1:9100` do jobu `node` v `prometheus.yml`,
    - Proxmox: *prometheus-pve-exporter* s API tokenem.
- Mezi 6. 12. 2026 15:04 a 8. 12. 2026 16:32 se nic neukládalo: Telegraf spadl při restartu Langary a firmware 0.6 navíc začal posílat data jinam. Opraveno: Telegraf se při nedostupném brokeru zkouší připojit znovu (`startup_error_behavior = "retry"`) a systemd ho vždy restartuje (`/etc/systemd/system/telegraf.service.d/override.conf`). Původní konfigurace je v `/etc/telegraf/telegraf.conf.pred-fw06`.
- Údaje z helmy (měření `helma`) se ukládají, ale zatím nemají vlastní panel. V dashboardu **MQTT broker a toky dat** je vidět jen, kdy helma naposledy poslala data.
- Admin heslo Grafany v `/root/monitoring-credentials.env` už neplatí (8. 12. 2026), někdo ho v Grafaně změnil. Nové heslo zapiš do souboru, aby fungovaly skripty a obnova.
- Testovací ovladač roveru (`experimenty/ovladac`) má zatím smyšlenou adresu MQTT serveru (`192.168.50.10`). Skutečný broker je `10.20.0.11:1883`.
