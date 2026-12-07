# Web nejde (chat, kamery, soubory)

Všechny weby `.emmc` jdou přes [Novu](../infrastruktura/nova.md):

| Web | Co to je | Kde aplikace běží |
|---|---|---|
| <http://chat.emmc> | chat | Langara |
| <http://kamery.emmc> | kamery (ZoneMinder) | Langara |
| <http://files.emmc> | soubory (Filebrowser) | Langara + složky z Centauri |
| <http://grafana.emmc> | Grafana | helios |

Otevři v prohlížeči web, který nejde.

**Co ukáže prohlížeč?**

[Server nebyl nalezen](dns.md){ .md-button .md-button--primary }
[Nelze se připojit / načítá se donekonečna](nova-restart.md){ .md-button }
[Chyba 502 / 503 / 504](web-aplikace.md){ .md-button }
[Soubory: web jde, ale složky jsou prázdné](web-soubory.md){ .md-button }

!!! info "Co znamená chyba 502"
    Nova (brána) funguje, ale aplikace za ní neodpovídá. Je potřeba restartovat aplikaci na Langaře nebo helios.


---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
