# Langara – aplikační server

## K čemu slouží

Langara je aplikační server s Debianem (virtuální stroj **102** na [Proxmoxu](proxmox.md)). Běží na něm:

- **MQTT broker** (Mosquitto 2.0, port `1883`). Přes něj komunikují skafandry, rover a jeho ovladače a z něj bere data [Grafana na heliosu](helios.md). Témata, která se ukládají, jsou popsaná na stránce [Helios](helios.md#co-se-z-mqtt-uklada).
- **webová aplikace** na portu `8000` (z internetu přesměrovaná z portu 80) a `8080` (přes VPN tunel), viz [OPNsense – firewall](opnsense.md#firewall-co-kdo-smi).

Když Langara neběží, skafandry a rover jsou offline. Postup je ve stromu [Skafandr nemá spojení](../co-delat-kdyz/skafandry.md).

## Přístup

| Co | Hodnota |
|---|---|
| Adresa | `10.20.0.11` |
| Proxmox | VM 102, 4 CPU, 8 GB RAM, disk 256 GB, start po zapnutí: ano |
| Konzole | v Proxmoxu → **102 (Langara) → Console** |
| Přihlašovací údaje | ptej se správce *(hesla sem nepiš)* |

## Běžné úkony

Co právě chodí přes MQTT (z libovolného stroje s `mosquitto-clients`, např. z heliosu):

```bash
mosquitto_sub -h 10.20.0.11 -t 'mise/#' -t 'rover/#' -v
```

## Známé problémy

- MQTT broker pouští klienty **bez hesla**. Kdokoli v síti velitelství může posílat data i příkazy roveru.
- Návod Rover a testovací ovladač mají zatím smyšlenou adresu MQTT serveru (`192.168.50.10`). Skutečný je `10.20.0.11:1883`.
