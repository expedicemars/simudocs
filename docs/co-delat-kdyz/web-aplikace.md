# Brána funguje, ale aplikace ne (chyba 502)

Nova požadavek přijala, ale aplikace za ní neodpovídá. Restartuj aplikaci podle toho, který web nejde.

**Grafana** (`grafana.emmc`): postupuj podle [Grafana nejde](grafana.md).

**Chat, kamery nebo soubory** běží na Langaře:

1. Přihlas se na Langaru: `ssh root@10.20.0.11` (návod: [Příkazový řádek](../navody/prikazovy-radek.md)).
2. Podívej se, co běží: `docker ps`. Každá aplikace by měla mít stav *Up*.
3. Restartuj aplikaci, která nejde:

    | Web | Příkaz |
    |---|---|
    | `chat.emmc` | `cd /root/simuchat-flask && docker compose up -d && docker compose restart` |
    | `kamery.emmc` | `cd /root/zoneminder && docker compose up -d && docker compose restart` |
    | `files.emmc` | `cd /root/filebrowser && docker compose up -d && docker compose restart` |

4. Počkej 1 minutu a web obnov.

Když Langara přes SSH vůbec neodpovídá, restartuj ji v Proxmoxu (**102 (Langara)**, návod: [Jak na Proxmox](../navody/proxmox.md)). Po restartu Langary restartuj na heliosu i Telegraf (`sudo systemctl restart telegraf`), jinak Grafana přestane dostávat data.

**Funguje to teď?**

[Ano](vyreseno.md){ .md-button .md-button--primary }
[Ne](eskalace.md){ .md-button }

Podrobnosti o aplikacích: [Langara](../infrastruktura/debian-app.md).

---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
