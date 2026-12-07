# Weby zvenku nejdou (*.emmc.krausj.cz)

Zvenku vede cesta: **internet → VPS → Tailscale → Nova → aplikace** ([jak to funguje](../infrastruktura/vzdaleny-pristup.md)). Najdi, kde se přerušila.

1. **Jde web zevnitř simulátoru?** Otevři ze sítě velitelství stejný web s koncovkou `.emmc` (např. <http://chat.emmc>). Pokud nejde ani zevnitř, problém není ve vzdáleném přístupu → [Web nejde](nova.md).
2. **Co ukáže prohlížeč zvenku?**
    - Okno pro **jméno a heslo** → VPS funguje. Pokud po přihlášení přijde chyba 502, VPS se nedostane na Novu, pokračuj krokem 3.
    - **Stránka nenalezena / nelze se připojit** → nefunguje VPS. To je práce pro správce.
3. **Je v simulátoru internet?** Bez internetu se Nova s VPS nespojí → [Není internet](internet.md).
4. **Je Nova v Tailscale?** Na Nově (`ssh root@10.20.0.254`) spusť `tailscale status`. Řádek `caddy-vrane` nesmí hlásit *offline*. Pokud Nova sama hlásí, že je odhlášená (*Logged out*), musí ji správce znovu přihlásit (`tailscale up`). Jinak zkus `systemctl restart tailscaled` a počkej 1 minutu.

**Funguje to teď?**

[Ano](vyreseno.md){ .md-button .md-button--primary }
[Ne](eskalace.md){ .md-button }

---
[:material-home: Na začátek](index.md) · [:material-phone: Kontaktovat správce](eskalace.md)
