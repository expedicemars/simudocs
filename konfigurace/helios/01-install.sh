#!/bin/bash
# Instalace monitoringu na helios (Debian 13). Spouštět jako root. Idempotentní.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
CRED=/root/monitoring-credentials.env
# Existující MQTT broker ostrovní sítě (Mosquitto na 10.20.0.11, zatím bez hesla)
MQTT_BROKER="${MQTT_BROKER:-tcp://10.20.0.11:1883}"
umask 077

gen() { tr -dc 'A-Za-z0-9' </dev/urandom | head -c 24 || true; }

# ---------- hesla / tokeny (vygenerují se jen jednou) ----------
if [ ! -f "$CRED" ]; then
  cat >"$CRED" <<EOF
GRAFANA_ADMIN_PASS=$(gen)
GRAFANA_POSADKA_PASS=$(gen)
INFLUX_ADMIN_PASS=$(gen)
INFLUX_TOKEN=$(gen)$(gen)
EOF
fi
chmod 600 "$CRED"
# shellcheck disable=SC1090
. "$CRED"
umask 022

# ---------- repozitáře ----------
install -d -m 755 /etc/apt/keyrings
[ -f /etc/apt/keyrings/grafana.gpg ] || curl -fsSL https://apt.grafana.com/gpg.key | gpg --dearmor -o /etc/apt/keyrings/grafana.gpg
echo "deb [signed-by=/etc/apt/keyrings/grafana.gpg] https://apt.grafana.com stable main" >/etc/apt/sources.list.d/grafana.list
[ -f /etc/apt/keyrings/influxdata.gpg ] || curl -fsSL https://repos.influxdata.com/influxdata-archive.key | gpg --dearmor -o /etc/apt/keyrings/influxdata.gpg
echo "deb [signed-by=/etc/apt/keyrings/influxdata.gpg] https://repos.influxdata.com/debian stable main" >/etc/apt/sources.list.d/influxdata.list
apt-get -qq update

apt-get -y -qq install grafana influxdb2 influxdb2-cli telegraf mosquitto-clients \
  prometheus prometheus-node-exporter prometheus-blackbox-exporter unattended-upgrades >/dev/null

# ---------- InfluxDB 2 (jen localhost) ----------
install -d /etc/influxdb
cat >/etc/influxdb/config.toml <<'EOF'
bolt-path = "/var/lib/influxdb/influxd.bolt"
engine-path = "/var/lib/influxdb/engine"
http-bind-address = "127.0.0.1:8086"
reporting-disabled = true
EOF
systemctl enable influxdb; systemctl restart influxdb
for i in $(seq 30); do influx ping --host http://127.0.0.1:8086 >/dev/null 2>&1 && break; sleep 1; done
if ! influx org list --host http://127.0.0.1:8086 --token "$INFLUX_TOKEN" >/dev/null 2>&1; then
  influx setup --host http://127.0.0.1:8086 --force \
    --username admin --password "$INFLUX_ADMIN_PASS" --token "$INFLUX_TOKEN" \
    --org mise --bucket senzory --retention 0
fi
IFX="--host http://127.0.0.1:8086 --token $INFLUX_TOKEN --org mise"
influx bucket list $IFX --name system >/dev/null 2>&1 || influx bucket create $IFX --name system --retention 90d

# ---------- Telegraf: MQTT (existující broker) -> InfluxDB ----------
cat >/etc/default/telegraf <<EOF
INFLUX_TOKEN=$INFLUX_TOKEN
MQTT_BROKER=$MQTT_BROKER
EOF
chmod 640 /etc/default/telegraf; chown root:telegraf /etc/default/telegraf
cat >/etc/telegraf/telegraf.conf <<'EOF'
[agent]
  interval = "10s"
  flush_interval = "5s"
  omit_hostname = true

# Skafandry (firmware 0.6): skafandr/<id>/pocitac/stav, JSON zhruba 1x za sekundu.
# Z JSONu se berou hodnoty "h" (kyslík, CO2, tep…), "zbyva_s", stav EVA, alarm, signál WiFi.
[[inputs.mqtt_consumer]]
  servers = ["${MQTT_BROKER}"]
  startup_error_behavior = "retry"
  topics = ["skafandr/+/pocitac/stav"]
  client_id = "helios-telegraf-skafandr"
  data_format = "json"
  json_string_fields = ["eva_stav", "alarm_text"]
  name_override = "skafandr"
  fieldinclude = ["h_*", "zbyva_s_*", "sit_rssi", "uptime_s", "alarm_uroven", "alarm_text", "eva_stav", "eva_cas_s"]
  tagexclude = ["topic"]
  [[inputs.mqtt_consumer.topic_parsing]]
    topic = "skafandr/+/pocitac/stav"
    tags = "_/id/_/_"

# Helmy skafandrů: skafandr/<id>/helmet/telemetry (Raspberry Pi v helmě)
[[inputs.mqtt_consumer]]
  servers = ["${MQTT_BROKER}"]
  startup_error_behavior = "retry"
  topics = ["skafandr/+/helmet/telemetry"]
  client_id = "helios-telegraf-helma"
  data_format = "json"
  name_override = "helma"
  fieldinclude = ["uptime_s", "cpu_temp_c", "load1", "mem_avail_mb", "wifi_dbm", "throttled"]
  tagexclude = ["topic"]
  [[inputs.mqtt_consumer.topic_parsing]]
    topic = "skafandr/+/helmet/telemetry"
    tags = "_/id/_/_"

# Stav spojení (online/offline) skafandrů, roveru a ovladačů roveru, stav pohybu roveru, kdo rover ovládá
[[inputs.mqtt_consumer]]
  servers = ["${MQTT_BROKER}"]
  startup_error_behavior = "retry"
  topics = ["skafandr/+/pocitac/online", "rover/online", "rover/state", "rover/control/+/online", "rover/control/active"]
  client_id = "helios-telegraf-stav"
  data_format = "value"
  data_type = "string"
  name_override = "stav"

# Další senzory (experimenty, habitat…): senzory/<misto>/<velicina>, obsah = číslo
[[inputs.mqtt_consumer]]
  servers = ["${MQTT_BROKER}"]
  startup_error_behavior = "retry"
  topics = ["senzory/+/+"]
  client_id = "helios-telegraf-senzory"
  data_format = "value"
  data_type = "float"
  name_override = "senzory"
  tagexclude = ["topic"]
  [[inputs.mqtt_consumer.topic_parsing]]
    topic = "senzory/+/+"
    tags = "_/misto/velicina"

# Další senzory v JSON: senzory_json/<misto>, obsah např. {"teplota":21.5,"vlhkost":40}
[[inputs.mqtt_consumer]]
  servers = ["${MQTT_BROKER}"]
  startup_error_behavior = "retry"
  topics = ["senzory_json/+"]
  client_id = "helios-telegraf-senzory-json"
  data_format = "json"
  name_override = "senzory_json"
  tagexclude = ["topic"]
  [[inputs.mqtt_consumer.topic_parsing]]
    topic = "senzory_json/+"
    tags = "_/misto"

# Statistiky MQTT brokeru ($SYS)
[[inputs.mqtt_consumer]]
  servers = ["${MQTT_BROKER}"]
  startup_error_behavior = "retry"
  topics = ["$SYS/broker/clients/connected", "$SYS/broker/messages/received", "$SYS/broker/messages/sent"]
  client_id = "helios-telegraf-sys"
  data_format = "value"
  data_type = "float"
  name_override = "mqtt_broker"

[[outputs.influxdb_v2]]
  urls = ["http://127.0.0.1:8086"]
  token = "${INFLUX_TOKEN}"
  organization = "mise"
  bucket = "senzory"
  namepass = ["skafandr", "helma", "stav", "senzory", "senzory_json"]

[[outputs.influxdb_v2]]
  urls = ["http://127.0.0.1:8086"]
  token = "${INFLUX_TOKEN}"
  organization = "mise"
  bucket = "system"
  namepass = ["mqtt_broker"]
EOF
systemctl enable telegraf; systemctl restart telegraf

# ---------- Prometheus + exportery (jen localhost) ----------
echo 'ARGS="--web.listen-address=127.0.0.1:9100 --collector.systemd"' >/etc/default/prometheus-node-exporter
echo 'ARGS="--config.file /etc/prometheus/blackbox.yml --web.listen-address=127.0.0.1:9115"' >/etc/default/prometheus-blackbox-exporter
echo 'ARGS="--web.listen-address=127.0.0.1:9090 --storage.tsdb.retention.time=90d"' >/etc/default/prometheus
cat >/etc/prometheus/blackbox.yml <<'EOF'
modules:
  icmp:
    prober: icmp
    timeout: 3s
    icmp:
      preferred_ip_protocol: ip4
  tcp_connect:
    prober: tcp
    timeout: 3s
  http_2xx:
    prober: http
    timeout: 5s
    http:
      preferred_ip_protocol: ip4
      tls_config:
        insecure_skip_verify: true
EOF
install -d /etc/prometheus/targets
# Seznamy cílů – upravují se tady, Prometheus je načte sám (do 5 min).
[ -f /etc/prometheus/targets/ping.yml ] || cat >/etc/prometheus/targets/ping.yml <<'EOF'
# Stroje, které se pingají (dostupnost + odezva). "nazev" = co se ukáže v Grafaně.
# Názvy podle DHCP rezervací v OPNsense.
- targets: ["10.20.0.1"]
  labels: { nazev: "OPNsense (brána)" }
- targets: ["10.20.0.2"]
  labels: { nazev: "Proxmox (pve)" }
- targets: ["10.20.0.11"]
  labels: { nazev: "Langara (aplikace, MQTT)" }
- targets: ["10.20.0.13"]
  labels: { nazev: "DESKTOP-JQTJI0D" }
- targets: ["10.20.0.16"]
  labels: { nazev: "Centauri (AD, DNS)" }
- targets: ["10.20.0.17"]
  labels: { nazev: "helios (Grafana)" }
- targets: ["10.20.0.254"]
  labels: { nazev: "nova (caddy, chat, telemetry)" }
- targets: ["10.30.0.1"]
  labels: { nazev: "OPNsense – síť posádky" }
EOF
[ -f /etc/prometheus/targets/tcp.yml ] || cat >/etc/prometheus/targets/tcp.yml <<'EOF'
# Služby (adresa:port), u kterých se kontroluje, že odpovídají.
- targets: ["10.20.0.16:53"]
  labels: { nazev: "DNS (10.20.0.16:53)" }
- targets: ["10.20.0.11:1883"]
  labels: { nazev: "MQTT broker (10.20.0.11:1883)" }
EOF
[ -f /etc/prometheus/targets/http.yml ] || cat >/etc/prometheus/targets/http.yml <<'EOF'
# Webové stránky / rozhraní, které musí odpovídat (HTTP 2xx).
- targets: ["http://127.0.0.1/api/health"]
  labels: { nazev: "Grafana (helios)" }
- targets: ["https://10.20.0.2:8006/"]
  labels: { nazev: "Proxmox – web" }
- targets: ["https://10.20.0.1/"]
  labels: { nazev: "OPNsense – web" }
EOF
cat >/etc/prometheus/prometheus.yml <<'EOF'
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: prometheus
    static_configs: [{ targets: ["127.0.0.1:9090"] }]

  - job_name: node
    static_configs:
      - targets: ["127.0.0.1:9100"]
        labels: { nazev: "helios" }
    # další stroje s node_exporterem přidej sem, např.:
    #  - targets: ["10.20.0.1:9100"]
    #    labels: { nazev: "OPNsense" }

  - job_name: ping
    metrics_path: /probe
    params: { module: [icmp] }
    file_sd_configs: [{ files: ["/etc/prometheus/targets/ping.yml"] }]
    relabel_configs: &probe
      - { source_labels: [__address__], target_label: __param_target }
      - { source_labels: [__param_target], target_label: instance }
      - { target_label: __address__, replacement: "127.0.0.1:9115" }

  - job_name: tcp
    metrics_path: /probe
    params: { module: [tcp_connect] }
    file_sd_configs: [{ files: ["/etc/prometheus/targets/tcp.yml"] }]
    relabel_configs: *probe

  - job_name: http
    metrics_path: /probe
    params: { module: [http_2xx] }
    file_sd_configs: [{ files: ["/etc/prometheus/targets/http.yml"] }]
    relabel_configs: *probe
EOF
promtool check config /etc/prometheus/prometheus.yml
systemctl enable prometheus prometheus-node-exporter prometheus-blackbox-exporter
systemctl restart prometheus-node-exporter prometheus-blackbox-exporter prometheus

# ---------- Grafana ----------
install -d -o root -g grafana -m 750 /etc/grafana/provisioning/datasources /etc/grafana/provisioning/dashboards
install -d -o grafana -g grafana /var/lib/grafana/dashboards /var/lib/grafana/dashboards/posadka /var/lib/grafana/dashboards/sit
cat >/etc/grafana/provisioning/datasources/helios.yaml <<EOF
apiVersion: 1
datasources:
  - name: Prometheus
    uid: prometheus
    type: prometheus
    access: proxy
    url: http://127.0.0.1:9090
    isDefault: true
  - name: InfluxDB (senzory)
    uid: influx-senzory
    type: influxdb
    access: proxy
    url: http://127.0.0.1:8086
    jsonData: { version: Flux, organization: mise, defaultBucket: senzory }
    secureJsonData: { token: "$INFLUX_TOKEN" }
EOF
chown root:grafana /etc/grafana/provisioning/datasources/helios.yaml; chmod 640 /etc/grafana/provisioning/datasources/helios.yaml
cat >/etc/grafana/provisioning/dashboards/helios.yaml <<'EOF'
apiVersion: 1
providers:
  - name: posadka
    folder: "Mise – posádka"
    folderUid: posadka
    type: file
    allowUiUpdates: true
    options: { path: /var/lib/grafana/dashboards/posadka }
  - name: sit
    folder: "Správa sítě"
    folderUid: sit
    type: file
    allowUiUpdates: true
    options: { path: /var/lib/grafana/dashboards/sit }
EOF
chown root:grafana /etc/grafana/provisioning/dashboards/helios.yaml
# port 80 bez roota
# Telegraf se po výpadku brokeru (restart Langary) zkouší připojit pořád znovu
install -d /etc/systemd/system/telegraf.service.d
cat >/etc/systemd/system/telegraf.service.d/override.conf <<'EOF'
[Unit]
StartLimitIntervalSec=0

[Service]
Restart=always
RestartSec=10
EOF
systemctl daemon-reload

install -d /etc/systemd/system/grafana-server.service.d
cat >/etc/systemd/system/grafana-server.service.d/override.conf <<'EOF'
[Service]
AmbientCapabilities=CAP_NET_BIND_SERVICE
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
EOF
python3 - <<'PY'
import re
p='/etc/grafana/grafana.ini'
s=open(p).read()
def setv(sec,key,val):
    global s
    m=re.search(r'^\[%s\]\s*$'%re.escape(sec), s, re.M)
    start=m.end(); nxt=re.search(r'^\[', s[start:], re.M); end=start+(nxt.start() if nxt else len(s)-start)
    body=s[start:end]
    pat=re.compile(r'^;?\s*%s\s*=.*$'%re.escape(key), re.M)
    if pat.search(body): body=pat.sub(lambda _: '%s = %s'%(key,val), body, count=1)
    else: body='\n%s = %s'%(key,val)+body
    s=s[:start]+body+s[end:]
setv('server','http_port','80')
setv('server','domain','10.20.0.17')
setv('server','root_url','http://10.20.0.17/')
setv('analytics','reporting_enabled','false')
setv('analytics','check_for_updates','false')
setv('analytics','check_for_plugin_updates','false')
setv('analytics','feedback_links_enabled','false')
setv('users','allow_sign_up','false')
setv('users','default_language','cs-CZ')
setv('users','default_theme','dark')
setv('auth.anonymous','enabled','false')
setv('news','news_feed_enabled','false')
setv('dashboards','default_home_dashboard_path','/var/lib/grafana/dashboards/posadka/prehled-mise.json')
open(p,'w').write(s)
PY
systemctl daemon-reload
systemctl enable grafana-server
echo "INSTALL_DONE"
