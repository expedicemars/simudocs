# Centauri – Active Directory a DNS

## K čemu slouží

Centauri je Windows server (virtuální stroj **107** na [Proxmoxu](proxmox.md)) a dělá tři věci:

- **Active Directory** – účty a přihlašování na počítače v doméně,
- **DNS** pro celou síť – OPNsense ho všem rozdává v DHCP (velitelství i posádka). Překládá jména `.emmc` (např. `chat.emmc`) i internetová jména.
- **sdílené složky** `EMMC`, `posadka` a `programy` (`\\centauri\…`). Přes web je zpřístupňuje Filebrowser na [Langaře](debian-app.md#soubory-filebrowser) (`files.emmc`).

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
| `kamery.emmc` | `10.20.0.254` (Nova) |
| `files.emmc` | `10.20.0.254` (Nova) |
| `grafana.emmc` | `10.20.0.254` (Nova) |
| `centauri.centauri.emmc` | `10.20.0.16` (Centauri, pro sdílené složky) |
| `opnsense.emmc` | `10.20.0.1` |

Všechny weby míří na Novu, ta podle jména rozhodne, kam požadavek pošle. Nový záznam přidáš v *DNS Manager* (*Server Manager → Tools → DNS*) → zóna `emmc` → *New Host (A)*.

## Známé problémy

- Grafana má jméno `grafana.emmc` (přes Novu). Jméno `helios.emmc` neexistuje, přímo jde helios jen na <http://10.20.0.17/>.
- V DHCP na OPNsense zůstala rezervace `10.20.0.15 domain-controller` po starém stroji, která se už nepoužívá. Dá se smazat v *Services → DHCPv4 → velitelstvi*.
