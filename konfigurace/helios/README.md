# helios – instalace Grafany a monitoringu

Skripty, kterými byl nainstalován server **helios** (10.20.0.17, Debian 13).
Popis toho, co na serveru běží a jak se to používá, je v
[docs/infrastruktura/helios.md](../../docs/infrastruktura/helios.md).

| Soubor | Co dělá |
|---|---|
| `01-install.sh` | repozitáře Grafana a InfluxData, instalace a konfigurace všech služeb, vygenerování hesel do `/root/monitoring-credentials.env`. MQTT broker se bere z proměnné `MQTT_BROKER` (výchozí `tcp://10.20.0.11:1883`) |
| `02-grafana.sh` | dashboardy, heslo admina, uživatel `posadka`, oprávnění složek, záloha, automatické aktualizace |
| `helios-zaloha` | denní záloha (instaluje se do `/usr/local/sbin/`) |
| `gen_dashboards.py` | generuje JSON dashboardy do `dashboards/` (po úpravě spusť znovu) |
| `dashboards/` | vygenerované dashboardy (`posadka/`, `sit/`) |

## Instalace na čistý Debian

```bash
scp -r konfigurace/helios jirka@10.20.0.17:/tmp/
ssh jirka@10.20.0.17
sudo apt install -y curl gnupg jq
sudo bash /tmp/helios/01-install.sh
sudo bash /tmp/helios/02-grafana.sh
```

Oba skripty jde spustit znovu, nic nerozbijí. Hesla se nemění, dokud existuje
`/root/monitoring-credentials.env`. Výjimka: `01-install.sh` vždy přepíše
konfiguraci služeb (`telegraf.conf`, `prometheus.yml`, `grafana.ini`…). Seznamy
hlídaných strojů v `/etc/prometheus/targets/` nechá, jak jsou.

## Úprava dashboardu

1. Uprav `gen_dashboards.py` a spusť `python3 gen_dashboards.py`.
2. Nahraj JSON na server do `/var/lib/grafana/dashboards/<složka>/`.
3. Restartuj Grafanu: `systemctl restart grafana-server`.

Dashboard upravený v Grafaně jde taky vyexportovat (*Export → JSON*) a uložit sem.
