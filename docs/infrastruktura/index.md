# Infrastruktura

Přehled toho, co v síti běží (stav k 5. 12. 2026). Všechny servery jsou virtuální stroje na jednom fyzickém serveru s [Proxmoxem](proxmox.md). Podrobnosti jsou na podstránkách.

```mermaid
flowchart TB
    INET((Internet)) --- OPN
    subgraph PVE[Fyzický server – Proxmox 10.20.0.2]
        OPN[Cerberus – OPNsense<br/>router / firewall]
        LAN[Langara<br/>MQTT broker]
        NOV[Nova<br/>caddy]
        CEN[Centauri<br/>DNS]
        HEL[helios<br/>Grafana]
    end
    OPN --- VEL
    OPN --- POS
    OPN -. VPN WireGuard .- WG[Správci zvenku<br/>10.21.0.0/24]
    subgraph VEL[Síť velitelstvi 10.20.0.0/24]
        SK[Skafandry, počítače velitelství<br/>z DHCP]
    end
    subgraph POS[Síť posadka 10.30.0.0/24]
        DEV[tablety, kamery]
    end
```

## Sítě

| Síť | Rozsah | Brána | K čemu |
|---|---|---|---|
| velitelstvi | `10.20.0.0/24` | `10.20.0.1` | servery, velitelství (EMMC), skafandry |
| posadka | `10.30.0.0/24` | `10.30.0.1` | zařízení posádky; smí jen na novu a DNS |
| VPN správců | `10.21.0.0/24` | `10.21.0.1` | přístup zvenku přes WireGuard |

Podrobnosti (DHCP, firewall, VPN) jsou na stránce [OPNsense](opnsense.md).

## Stroje

| Stroj | Role | Adresa | Stránka |
|---|---|---|---|
| Proxmox (`pve`) | hypervisor | `10.20.0.2`, web `:8006` | [Proxmox](proxmox.md) |
| Cerberus (OPNsense) | router, firewall, DHCP, VPN | `10.20.0.1`, `10.30.0.1` | [OPNsense](opnsense.md) |
| Langara | MQTT broker pro skafandry, rover a senzory; web `:8000` | `10.20.0.11` | [Helios](helios.md#co-se-z-mqtt-uklada) |
| domain-controller | rezervace v DHCP, žádný běžící stroj | `10.20.0.15` | [AD](ad-server.md) |
| Centauri | Windows, DNS pro celou síť | `10.20.0.16` | – |
| helios | Grafana, monitoring | `10.20.0.17` | [Helios](helios.md) |
| Nova | reverzní proxy caddy (`chat.emmc`, `telemetry.emmc`) | `10.20.0.254` | – |
| DESKTOP-JQTJI0D | počítač s Windows (mimo Proxmox) | `10.20.0.13` | – |
| Debian | aplikace | TODO | [Debian](debian-app.md) |
