# Zkus se k Proxmoxu dostat s ruční adresou

Adresy přiděluje router (Cerberus), a ten nejspíš neběží. Proxmox má ale pevnou adresu, takže se k němu dostaneš, když si adresu nastavíš ručně.

1. Nastav počítači adresu `10.20.0.250` podle návodu [Jak dát počítači adresu ručně](../navody/rucni-adresa.md).
2. Otevři **<https://10.20.0.2:8006>**.

**Otevře se teď Proxmox?**

[Ano](sit-cerberus.md){ .md-button .md-button--primary }
[Ne](eskalace.md){ .md-button }

!!! warning "Nezapomeň"
    Až bude síť zase fungovat, vrať adresu na automatickou.


---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
