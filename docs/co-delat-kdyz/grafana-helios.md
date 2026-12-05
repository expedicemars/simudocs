# Běží helios (Grafana)?

helios je server s Grafanou. **Po výpadku proudu se nezapne sám**, to je nejčastější důvod.

1. Otevři Proxmox (návod: [Jak na Proxmox](../navody/proxmox.md)).
2. Vlevo ve stromu najdi **105 (helios)**.
    - Ikona má **zelenou šipku** → stroj běží. Klikni na něj a vpravo nahoře dej **Shutdown ▾ → Reboot**.
    - Ikona je **šedá** → stroj neběží. Klikni na něj a vpravo nahoře dej **Start**.
3. Počkej **2 minuty**, než stroj naběhne.

**Funguje to teď?**

[Ano](vyreseno.md){ .md-button .md-button--primary }
[Ne](eskalace.md){ .md-button }

---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
