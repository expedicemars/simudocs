# Soubory: web jde, ale složky jsou prázdné

Filebrowser (`files.emmc`) jen zobrazuje sdílené složky z **Centauri**. Když jsou prázdné nebo hlásí chybu, Langara se na Centauri nedostala.

1. Běží Centauri? V Proxmoxu **107 (Centauri)** musí mít zelenou šipku. Pokud ne, dej **Start** a počkej 5 minut.
2. Restartuj Filebrowser, aby se složky připojily znovu: na Langaře (`ssh root@10.20.0.11`) spusť `cd /root/filebrowser && docker compose down && docker compose up -d`.
3. Pokud to hlásí chybu připojení (*mount error*), Langara nepřeloží jméno `centauri.centauri.emmc` nebo nesedí heslo účtu `velitelstvi`. To je práce pro správce.

**Jsou složky vidět?**

[Ano](vyreseno.md){ .md-button .md-button--primary }
[Ne](eskalace.md){ .md-button }

---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
