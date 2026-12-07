# Dočasné řešení: DNS z routeru

Když Centauri nejde rozchodit, můžeš na svém počítači dočasně používat DNS na routeru. Ten zná `chat.emmc` a umí internet. Ostatní jména (`kamery.emmc`, `files.emmc`, `grafana.emmc`) ale **nezná**. **Nejde přes něj přihlášení do domény (AD).**

1. Otevři nastavení adresy podle [Jak dát počítači adresu ručně](../navody/rucni-adresa.md), kroky 1–3.
2. Adresu IP nech **automaticky**. Jen dole zaškrtni **Použít následující adresy serverů DNS** a napiš `10.20.0.1`.
3. **OK** → **OK** a zkus `nslookup chat.emmc`.

Pak kontaktuj správce kvůli Centauri.

[Kontaktovat správce](eskalace.md){ .md-button .md-button--primary }

---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
