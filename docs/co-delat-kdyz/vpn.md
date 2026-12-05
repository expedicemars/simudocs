# Vzdálený přístup (VPN) nejde

VPN (WireGuard) slouží správcům k přístupu do simulátoru zvenku.

1. Funguje v simulátoru internet? Pokud ne, VPN nemůže fungovat → [Není internet](internet.md).
2. V OPNsense (<https://10.20.0.1>) otevři **VPN → WireGuard → Status**. U tvého zařízení by měl být čas posledního spojení (*handshake*) nedávno.
3. V aplikaci WireGuard na svém zařízení tunel vypni a zapni.

**Funguje VPN?**

[Ano](vyreseno.md){ .md-button .md-button--primary }
[Ne](eskalace.md){ .md-button }

Podrobnosti o VPN jsou na stránce [OPNsense](../infrastruktura/opnsense.md#vpn-wireguard).


---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
