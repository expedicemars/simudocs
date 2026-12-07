# Proxmox (hypervisor)

## K čemu slouží

Proxmox VE běží přímo na fyzickém serveru a spouští všechny virtuální stroje ostrovní sítě, včetně routeru OPNsense. **Když neběží Proxmox, nefunguje nic**: síť, DNS, MQTT ani Grafana.

## Přístup

- Web: <https://10.20.0.2:8006/> (z velitelské sítě nebo přes VPN). Certifikát je vlastní, prohlížeč bude varovat.
- Účet: `root`, realm *Linux PAM*. Kde je heslo, se ptej správce sítě. *(hesla sem nepiš)*
- Pro čtení stavu (monitoring, dokumentace) existuje uživatel `claude@pve` s API tokenem a rolí **PVEAuditor**. Ten smí jen číst.

## Hardware

| Co | Hodnota |
|---|---|
| Uzel | `pve`, Proxmox VE 8.4 |
| Procesor | Intel Xeon E5-2420, 24 vláken |
| Paměť | 62 GB |
| Disk | RAID řadič Dell PERC H710, jeden virtuální disk 3 TB |

## Sítě

| Most | Fyzický port | Adresa Proxmoxu | Síť |
|---|---|---|---|
| `vmbr0` | `eno1` (vestavěný port 1) | `10.10.10.100/24`, brána `10.10.10.1` | **wan** – místní síť / repeater, odtud internet |
| `vmbr1` | `eno2` (vestavěný port 2) | `10.20.0.2/24` | **velitelstvi** (`10.20.0.0/24`) |
| `vmbr2` | `enp12s0` (přídavná síťová karta) | – | **posadka** (`10.30.0.0/24`) |

Proxmox sám chodí do internetu přes `vmbr0` (síť nad OPNsense), ne přes OPNsense.

!!! question "Nesedí se stránkou Zapojení"
    Podle Proxmoxu je na **přídavné kartě** síť **posádky** a na **eth2** (`eno2`) síť **velitelství**. Stránka [Zapojení](../zapojeni.md) říká opak. Je potřeba ověřit na místě, jak jsou porty označené, a jednu ze stránek opravit.

## Virtuální stroje

| ID | Jméno | Systém | CPU / RAM / disk | Sítě | Start po zapnutí |
|---|---|---|---|---|---|
| 100 | **Cerberus** | [OPNsense](opnsense.md) – router, firewall | 2 / 4 GB / 32 GB | wan, velitelstvi, posadka | ano, **první** |
| 102 | **Langara** | Debian – [aplikace v Dockeru](debian-app.md) (MQTT, chat, kamery, soubory) | 4 / 8 GB / 256 GB | velitelstvi (`10.20.0.11`) | ano |
| 103 | **Nova** | Debian – [webová brána](nova.md) (Caddy, Tailscale) | 1 / 4 GB / 32 GB | velitelstvi (`10.20.0.254`) | ano |
| 105 | **helios** | Debian 13 – [Grafana a monitoring](helios.md) | 4 / 4 GB / 50 GB | velitelstvi (`10.20.0.17`) | **ne** ⚠️ |
| 107 | **Centauri** | Windows – [AD, DNS, sdílené složky](ad-server.md) | 6 / 8 GB / 1 TB | velitelstvi (`10.20.0.16`) | ano |

Ostatní (vypnuté) stroje jsou testovací a sem nepatří.

## Úložiště

| Úložiště | Typ | Co na něm je | Velikost |
|---|---|---|---|
| `local-lvm` | LVM-thin | disky virtuálních strojů | 2,6 TB (využito ~180 GB) |
| `local` | adresář | zálohy, ISO, šablony | 93 GB (využito ~24 GB) |

## Běžné úkony

### Pořadí startu po výpadku

Po zapnutí serveru Proxmox spustí stroje se zapnutým *Start at boot*. Nejdřív OPNsense (Cerberus, pořadí 1), pak ostatní. Celé nastartování trvá zhruba 10 minut.

Když se nějaký stroj nespustí: vyber ho vlevo ve stromu a klikni na **Start**. Co dělá, uvidíš v **Console**.

### Restart nebo vypnutí stroje

Klikni na stroj → **Shutdown** (korektní vypnutí) nebo **Reboot**. **Stop** je jako vytažení ze zásuvky, ten použij, jen když stroj nereaguje.

### Vypnutí celého serveru

Klikni na uzel `pve` → **Shutdown**. Proxmox nejdřív korektně vypne všechny virtuální stroje. Nevypínej server tlačítkem, pokud to jde jinak.

## Známé problémy

!!! danger "Nejsou nastavené zálohy virtuálních strojů"
    V Proxmoxu není žádná plánovaná záloha a na úložišti `local` žádné zálohy nejsou. Při chybě disku nebo omylu se stroje nedají obnovit. Doporučení: *Datacenter → Backup → Add*, všechny běžící stroje, každou noc, režim *Snapshot*, s udržováním několika posledních záloh. Ideálně na jiný disk než `local`, protože ten leží na stejném RAIDu.

- **helios nemá zapnutý *Start at boot*.** Po výpadku proudu se Grafana sama nespustí. Oprava: helios → *Options → Start at boot → Yes*.
- V DHCP je rezervace `10.20.0.15 domain-controller`, ale žádný běžící stroj tuhle adresu nemá. DNS pro síť dělá Centauri (`10.20.0.16`).
- Stroje mají zapnutého QEMU agenta, ale role PVEAuditor neumožňuje číst z něj adresy. Adresy výše jsou z DHCP rezervací v OPNsense.
