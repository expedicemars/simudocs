# Chybí všechna data

Nejspíš se zasekl některý program na heliosu.

1. V Proxmoxu restartuj **105 (helios)**: **Shutdown ▾ → Reboot** ([návod](../navody/proxmox.md)).
2. Počkej 2 minuty a obnov stránku Grafany.

**Jsou data zpátky?**

[Ano](vyreseno.md){ .md-button .md-button--primary }
[Ne](eskalace.md){ .md-button }

??? info "Pro pokročilé: kontrola přes SSH"
    ```bash
    ssh jirka@10.20.0.17
    systemctl status grafana-server telegraf influxdb prometheus
    journalctl -u telegraf -n 50
    df -h /
    ```
    Podrobnosti jsou na stránce [Helios](../infrastruktura/helios.md).


---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
