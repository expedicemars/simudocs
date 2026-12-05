#!/bin/bash
# Druhý krok: nahraje dashboardy, nastaví heslo admina, uživatele posádky a oprávnění složek.
# Spouštět jako root na heliosu ze složky, kde leží podsložka dashboards/. Idempotentní.
set -euo pipefail
cd "$(dirname "$0")"
. /root/monitoring-credentials.env

cp -r dashboards/posadka dashboards/sit /var/lib/grafana/dashboards/
curl -fsSL -m 60 https://grafana.com/api/dashboards/1860/revisions/latest/download \
  | jq '.uid="node-exporter" | .title="Server – detail (Node Exporter)" | .id=null' \
  >/var/lib/grafana/dashboards/sit/node-exporter.json
chown -R grafana:grafana /var/lib/grafana/dashboards

systemctl restart grafana-server
for i in $(seq 60); do curl -sf http://127.0.0.1/api/health >/dev/null && break; sleep 1; done
grafana cli --homepath /usr/share/grafana --config /etc/grafana/grafana.ini \
  admin reset-admin-password "$GRAFANA_ADMIN_PASS" >/dev/null

G="curl -s -u admin:$GRAFANA_ADMIN_PASS -H Content-Type:application/json http://127.0.0.1"
$G/api/users/lookup?loginOrEmail=posadka | jq -e .id >/dev/null 2>&1 || \
  $G/api/admin/users -d "{\"name\":\"Posádka\",\"login\":\"posadka\",\"email\":\"posadka@helios.emmc\",\"password\":\"$GRAFANA_POSADKA_PASS\"}"
$G/api/org/preferences -X PUT -d '{"homeDashboardUID":"prehled-mise","language":"cs-CZ","theme":"dark","timezone":"browser"}'
# Správa sítě: jen Editor a Admin; posádka (Viewer) ji nevidí
$G/api/folders/sit/permissions -d '{"items":[{"role":"Editor","permission":1},{"role":"Admin","permission":4}]}'
$G/api/folders/posadka/permissions -d '{"items":[{"role":"Viewer","permission":1},{"role":"Editor","permission":2},{"role":"Admin","permission":4}]}'

install -m 750 helios-zaloha /usr/local/sbin/helios-zaloha
DEBIAN_FRONTEND=noninteractive apt-get -y -qq install sqlite3 >/dev/null
echo '30 3 * * * root /usr/local/sbin/helios-zaloha' >/etc/cron.d/helios-zaloha
printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' >/etc/apt/apt.conf.d/20auto-upgrades
echo
echo "HOTOVO – Grafana: http://$(hostname -I | awk '{print $1}')/"
