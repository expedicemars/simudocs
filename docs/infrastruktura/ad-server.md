# Centauri – Active Directory a DNS

## K čemu slouží

Centauri je Windows server (virtuální stroj **107** na [Proxmoxu](proxmox.md)) a dělá dvě věci:

- **Active Directory** – účty a přihlašování na počítače v doméně,
- **DNS** pro celou síť – OPNsense ho všem rozdává v DHCP (velitelství i posádka). Překládá jména `.emmc` (např. `chat.emmc`, `telemetry.emmc`) i internetová jména.

Když Centauri neběží, nepřeloží se jména a nejde přihlášení do domény. Postup je ve stromu [Nejdou jména](../co-delat-kdyz/dns.md).

## Přístup

| Co | Hodnota |
|---|---|
| Adresa | `10.20.0.16` |
| Proxmox | VM 107, 6 CPU, 8 GB RAM, disk 1 TB, start po zapnutí: ano |
| Konzole | v Proxmoxu → **107 (Centauri) → Console** |
| Účet správce domény | kde je heslo, se ptej správce *(hesla sem nepiš)* |

## Nastavení

- Doména: *doplnit* (počítače dostávají příponu `emmc`).
- Jména služeb v DNS:

| Jméno | Adresa |
|---|---|
| `chat.emmc` | `10.20.0.254` (Nova) |
| `telemetry.emmc` | `10.20.0.254` (Nova) |
| `opnsense.emmc` | `10.20.0.1` |

Nový záznam přidáš v *DNS Manager* (*Server Manager → Tools → DNS*) → zóna `emmc` → *New Host (A)*.

## Známé problémy

- Chybí záznam `helios.emmc` → `10.20.0.17`, takže Grafana je zatím jen na adrese <http://10.20.0.17/>. Po přidání záznamu půjde i <http://helios.emmc/>.
- V DHCP na OPNsense zůstala rezervace `10.20.0.15 domain-controller` po starém stroji, která se už nepoužívá. Dá se smazat v *Services → DHCPv4 → velitelstvi*.
