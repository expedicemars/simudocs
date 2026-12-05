# Router nemá spojení ven

Internet přichází do serveru z místní sítě (kabelem nebo přes repeater) do portu **eth1**.

1. Zkontroluj kabel z místní sítě nebo z repeateru do serveru (viz [Zapojení](../zapojeni.md)).
2. **Repeater:** svítí? V aplikaci TP-Link zkontroluj, že je připojený k WiFi a má zapnuté **IP passthrough**.
3. **Místní síť:** funguje tam internet jiným zařízením (třeba telefonem)? Pokud ne, problém není u nás.
4. Restartuj router: v Proxmoxu **100 (Cerberus) → Shutdown ▾ → Reboot** ([návod](../navody/proxmox.md)). Počkej 3 minuty. Na chvíli vypadne celá síť.

**Je teď WAN_GW Online a internet funguje?**

[Ano](vyreseno.md){ .md-button .md-button--primary }
[Ne](eskalace.md){ .md-button }

---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
