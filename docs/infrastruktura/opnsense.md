# OPNsense – router a firewall

## K čemu slouží

OPNsense je virtuální stroj na [Proxmoxu](proxmox.md). Propojuje ostrovní síť s internetem a odděluje síť posádky od sítě velitelství. Zároveň:

- přiděluje adresy (DHCP) v obou sítích,
- hlídá, kdo kam smí (firewall),
- provozuje VPN (WireGuard) pro vzdálený přístup správců.

## Přístup

- Web: <https://10.20.0.1/> (z velitelské sítě). Certifikát je vlastní, prohlížeč bude varovat.
- Účet: `root`. Kde je heslo, se ptej správce sítě. *(hesla sem nepiš)*

## Sítě (rozhraní)

| Rozhraní | Název v OPNsense | Síť | Adresa OPNsense | K čemu |
|---|---|---|---|---|
| `vtnet0` | WAN | z DHCP od poskytovatele | z DHCP | internet |
| `vtnet1` | **velitelstvi** (LAN) | `10.20.0.0/24` | `10.20.0.1` | servery, velitelství (EMMC), skafandry |
| `vtnet2` | **posadka** (OPT2) | `10.30.0.0/24` | `10.30.0.1` | zařízení posádky v habitatu |
| `wg0` | wg | `10.21.0.0/24` | `10.21.0.1` | VPN pro správce (WireGuard, port 51820) |
| `wg1` | wg_client | – | `10.10.12.9` | odchozí VPN tunel na vzdálený server |

## DHCP

| Síť | Rozsah | DNS pro klienty |
|---|---|---|
| velitelstvi | `10.20.0.10` – `10.20.0.245` | `10.20.0.16` (centauri) |
| posadka | `10.30.0.10` – `10.30.0.250` | `10.20.0.16` (centauri) |

Pevné adresy (rezervace podle MAC):

| Adresa | Jméno | Co to je |
|---|---|---|
| `10.20.0.11` | Langara | MQTT broker (skafandry, rover); web na portu 8000/8080 |
| `10.20.0.13` | DESKTOP-JQTJI0D | počítač s Windows |
| `10.20.0.15` | domain-controller | Windows Server – Active Directory (viz [AD](ad-server.md)) |
| `10.20.0.16` | centauri | DNS pro celou síť |
| `10.20.0.17` | helios | [Grafana a monitoring](helios.md) |
| `10.20.0.254` | nova | reverzní proxy (caddy): `chat.emmc`, `telemetry.emmc` |
| `10.30.0.22` | IPC | kamera (má povolený internet) |
| `10.30.0.111` | Lenovo-Tab-M11 | tablet |
| `10.30.0.114` | – | kamera sprcha |
| `10.30.0.116` | – | kamera (druhá) |

Skafandry mají adresy z rozsahu velitelstvi (např. `10.20.0.165`, `10.20.0.166`), nejsou rezervované.

## DNS

- Klienti dostávají DNS server **centauri (10.20.0.16)**, ne OPNsense.
- Na OPNsense běží Unbound s vlastními záznamy `chat.emmc` a `telemetry.emmc` → `10.20.0.254` (nova). Klienti je uvidí, jen pokud centauri přeposílá dotazy na OPNsense.
- Sám OPNsense se ptá na `8.8.8.8` a `8.8.4.4`, takže bez internetu nic mimo síť nepřeloží.
- V konfiguraci zůstaly záznamy pro Dnsmasq (`caddy.emmc`, `chat.emmc`, `EMMC`), ale Dnsmasq je vypnutý, takže se nepoužívají.

## Firewall – co kdo smí

| Odkud | Kam | Povoleno |
|---|---|---|
| velitelstvi | kamkoli | ano (výchozí pravidlo) |
| VPN správců (`10.21.0.0/24`) | kamkoli | ano |
| posadka | nova `10.20.0.254` | ano (chat, telemetry) |
| posadka | centauri `10.20.0.16` | ano (DNS) |
| posadka – kamera `10.30.0.22` | internet | ano |
| posadka | **cokoli jiného** (internet, Grafana, MQTT…) | **ne** |
| internet | WireGuard (port 51820) | ano |
| internet, port 80 | Langara `10.20.0.11:8000` | ano (přesměrování portu) |
| VPN wg_client, port 80 | Langara `10.20.0.11:8080` | ano (přesměrování portu) |

V konfiguraci jsou i vypnutá pravidla, která se dají v případě potřeby zapnout: *pristup posadky k netu*, *povoleni komunikace na esp*, internet pro tablet.

!!! warning "Posádka nevidí Grafanu"
    Ze sítě posádky (`10.30.0.0/24`) zatím nejde otevřít Grafanu na heliosu (`10.20.0.17`). Firewall z ní pustí jen novu a centauri. Pokud má posádka Grafanu sledovat na svých zařízeních, přidej pravidlo na rozhraní **posadka**: zdroj *posadka net*, cíl `10.20.0.17`, TCP port 80. Další možnost je zpřístupnit Grafanu přes caddy na nově.

## VPN (WireGuard)

- **Server `main`** (port 51820, síť `10.21.0.0/24`) slouží správcům k přístupu do sítě zvenku. Každé zařízení má svého peera s adresou `10.21.0.x`.
- **Klient `WG_client`** je odchozí tunel na vzdálený server. Přes něj vede přesměrování portu na Langaru (`:8080`).
- Klíče a konfigurace klientů jsou v OPNsense: *VPN → WireGuard*.

## Běžné úkony

- **Kdo má jakou adresu:** *Services → DHCPv4 → Leases*.
- **Je internet?** *System → Gateways → Overview*. `WAN_GW` musí být online.
- **Záloha konfigurace:** *System → Configuration → Backups → Download configuration*. Soubor obsahuje hesla a klíče, nedávej ho do repozitáře.
- **Restart:** *Power → Reboot*. Síť na pár minut vypadne.

## Známé problémy

- Doménový řadič (`10.20.0.15`) při kontrole 5. 12. 2026 neodpovídal na ping.
- Jméno `helios.emmc` se nepřeloží, protože na centauri chybí DNS záznam. Grafana je zatím na <http://10.20.0.17/>.
