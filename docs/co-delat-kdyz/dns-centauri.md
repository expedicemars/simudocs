# Běží Centauri (AD, DNS)?

Centauri je server s Active Directory a DNS. Když nejede, nepřeloží se jména a nejde přihlášení na počítače v doméně.

1. Otevři Proxmox (návod: [Jak na Proxmox](../navody/proxmox.md)).
2. Vlevo ve stromu najdi **107 (Centauri)**.
    - Ikona má **zelenou šipku** → stroj běží. Klikni na něj a vpravo nahoře dej **Shutdown ▾ → Reboot**.
    - Ikona je **šedá** → stroj neběží. Klikni na něj a vpravo nahoře dej **Start**.
3. Počkej **5 minut (je to Windows)**, než stroj naběhne.
4. Znovu zkus `nslookup chat.emmc`.

**Funguje to teď?**

[Ano](vyreseno.md){ .md-button .md-button--primary }
[Ne](dns-docasne.md){ .md-button }

---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
