# Běží Cerberus (router)?

Cerberus je router (OPNsense). Když neběží, nikdo nedostane adresu a nefunguje síť ani internet.

1. Otevři Proxmox (návod: [Jak na Proxmox](../navody/proxmox.md)).
2. Vlevo ve stromu najdi **100 (Cerberus)**.
    - Ikona má **zelenou šipku** → stroj běží. Klikni na něj a vpravo nahoře dej **Shutdown ▾ → Reboot**.
    - Ikona je **šedá** → stroj neběží. Klikni na něj a vpravo nahoře dej **Start**.
3. Počkej **3 minuty**, než stroj naběhne.
4. Pokud máš ručně nastavenou adresu, vrať ji na automatickou ([návod](../navody/rucni-adresa.md)).

**Funguje to teď?**

[Ano](vyreseno.md){ .md-button .md-button--primary }
[Ne](sit-brana.md){ .md-button }

---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
