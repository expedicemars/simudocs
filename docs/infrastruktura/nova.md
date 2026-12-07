# Nova – webová brána

## K čemu slouží

Nova je malý server (Debian 12, TurnKey Linux), virtuální stroj **103** na [Proxmoxu](proxmox.md). Je to **jediná vstupní brána pro všechny weby** simulátoru:

- zevnitř sítě (`*.emmc`),
- zvenku přes internet (`*.emmc.krausj.cz`), viz [Vzdálený přístup](vzdaleny-pristup.md).

Sama žádnou aplikaci nemá. Program **Caddy** podle jména webu přepošle požadavek na správný server.

## Přístup

| Co | Hodnota |
|---|---|
| Adresa | `10.20.0.254`, v Tailscale `100.106.24.12` (jméno `nova-emmc`) |
| SSH | `ssh root@10.20.0.254` |
| Webmin (správa přes web) | <https://10.20.0.254:12321> |
| Proxmox | VM 103, 1 CPU, 4 GB RAM, disk 32 GB, start po zapnutí: ano |

## Weby

| Uvnitř | Zvenku | Kam vede | Co to je |
|---|---|---|---|
| `chat.emmc` | `chat.emmc.krausj.cz` | Langara `:8000` | chat posádky s velitelstvím (simuchat) |
| `kamery.emmc` | `kamery.emmc.krausj.cz` | Langara `:8090` | [kamery – živý obraz](debian-app.md#kamery-zivy-obraz) (go2rtc) |
| `files.emmc` | `files.emmc.krausj.cz` | Langara `:8087` | soubory (Filebrowser) |
| `grafana.emmc` | `grafana.emmc.krausj.cz` | helios `:80` | [Grafana](helios.md) |

Všechny weby na Nově jsou na portu 80 (HTTP). Šifrování (HTTPS) pro přístup zvenku dělá až Caddy na VPS.

Jména `*.emmc` musí být v DNS na [Centauri](ad-server.md) nasměrovaná na `10.20.0.254`.

## Nastavení

- Konfigurace: `/etc/caddy/Caddyfile`. Každý web je jeden blok:

    ```
    chat.emmc:80 {
        reverse_proxy 10.20.0.11:8000
    }
    ```

- Po změně: `systemctl reload caddy`. Kontrola: `caddy validate --config /etc/caddy/Caddyfile`.
- **Tailscale** (`tailscaled`) spojuje Novu s VPS. Stav: `tailscale status`.

## Přidání nového webu

1. Do `/etc/caddy/Caddyfile` přidej blok pro `nazev.emmc:80` (a případně `nazev.emmc.krausj.cz:80`) s `reverse_proxy` na adresu a port aplikace.
2. `systemctl reload caddy`.
3. Na Centauri přidej DNS záznam `nazev` → `10.20.0.254`.
4. Pro přístup zvenku přidej web i na VPS, viz [Vzdálený přístup](vzdaleny-pristup.md).

## Známé problémy

- V Caddyfile zůstal testovací web, který se nepoužívá. Při úklidu ho smaž.
- Caddy 2.6 z balíčku Debianu je starší verze. Funguje, ale nové funkce z dokumentace Caddy nemusí znát.
