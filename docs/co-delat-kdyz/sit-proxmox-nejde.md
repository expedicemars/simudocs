# Adresu máš, ale Proxmox se neotevře

Router přiděluje adresy, takže síť funguje. Nefunguje jen stránka Proxmoxu.

1. Zkontroluj, že píšeš přesně `https://10.20.0.2:8006`: **https**, a na konci **:8006**.
2. V [příkazovém řádku](../navody/prikazovy-radek.md) zkus `ping 10.20.0.2`.

Ať ping odpovídá nebo ne, tohle je práce pro správce. Proxmox může být zaseknutý a pomůže restart celého serveru, ale ten raději konzultuj.

[Kontaktovat správce](eskalace.md){ .md-button .md-button--primary }

---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
