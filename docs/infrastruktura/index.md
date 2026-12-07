# Infrastruktura

Přehled toho, co v síti běží (stav k 5. 12. 2026). Všechny servery jsou virtuální stroje na jednom fyzickém serveru s [Proxmoxem](proxmox.md). Podrobnosti jsou na podstránkách.

```mermaid
flowchart TB
    INET((Internet)) --- OPN
    subgraph PVE[Fyzický server – Proxmox 10.20.0.2]
        OPN[Cerberus – OPNsense<br/>router / firewall]
        LAN[Langara<br/>aplikace, MQTT]
        NOV[Nova<br/>webová brána]
        CEN[Centauri<br/>DNS]
        HEL[helios<br/>Grafana]
    end
    OPN --- VEL
    OPN --- POS
    NOV -. Tailscale .- VPS[VPS na internetu<br/>*.emmc.krausj.cz]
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
| VPN správců | `10.21.0.0/24` | `10.21.0.1` | WireGuard (bez veřejné IP jen omezeně) |

Podrobnosti (DHCP, firewall, VPN) jsou na stránce [OPNsense](opnsense.md). Jak se na weby dostat z internetu, popisuje [Vzdálený přístup](vzdaleny-pristup.md).

## Stroje

| Stroj | Role | Adresa | Stránka |
|---|---|---|---|
| Proxmox (`pve`) | hypervisor | `10.20.0.2`, web `:8006` | [Proxmox](proxmox.md) |
| Cerberus (OPNsense) | router, firewall, DHCP, VPN | `10.20.0.1`, `10.30.0.1` | [OPNsense](opnsense.md) |
| Langara | aplikace v Dockeru: MQTT, chat, kamery, soubory, Mumble | `10.20.0.11` | [Langara](debian-app.md) |
| Centauri | Windows: Active Directory, DNS, sdílené složky | `10.20.0.16` | [Centauri](ad-server.md) |
| helios | Grafana, monitoring | `10.20.0.17` | [Helios](helios.md) |
| Nova | webová brána (Caddy) pro `chat.emmc`, `kamery.emmc`, `files.emmc`, `grafana.emmc`, Tailscale | `10.20.0.254` | [Nova](nova.md) |
| DESKTOP-JQTJI0D | počítač s Windows (mimo Proxmox) | `10.20.0.13` | – |
