# Tablety a kamery posádky

Síť posádky (`10.30.0.…`) smí **jen** na Novu (weby `chat.emmc`, `kamery.emmc`, `files.emmc`, `grafana.emmc`), na DNS a na Langaru (MQTT pro skafandry). Internet ani ostatní servery (např. `10.20.0.17`) z ní nejdou. To je záměr, posádka musí používat jména `.emmc`.

**Co nejde?**

[Zařízení se nepřipojí k WiFi / nemá adresu](posadka-router.md){ .md-button .md-button--primary }
[Připojí se, ale nejde chat](nova.md){ .md-button }
[Kamera](posadka-router.md){ .md-button }
[Všechno je pomalé](sit-pomala.md){ .md-button }

!!! tip "Kamera v biolabu nemá obraz"
    - Posádka ji při sprchování odpojuje a zapomíná zapojit zpět. Hlídka to má kontrolovat a připomínat.
    - Kamera jede přes repeater `EM Simulace_ext`. Po znovupřipojení může dostat jinou adresu (na EM26 `10.30.0.200` místo `.116`) a pak ji web kamer nenajde. **Restartuj jen kameru, ne repeater**, a v OPNsense (*Services → DHCPv4 → Leases*) zkontroluj, jakou adresu dostala.

---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
