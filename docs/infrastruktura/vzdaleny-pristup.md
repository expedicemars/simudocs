# Vzdálený přístup

Simulátor nemá veřejnou IP adresu: internet dostává přes místní síť nebo repeater. Weby se proto zvenku zpřístupňují přes **VPS na internetu**, které je se simulátorem spojené přes **Tailscale**.

```mermaid
flowchart LR
    U[Uživatel na internetu] -- "HTTPS + přihlášení<br/>*.emmc.krausj.cz" --> V[VPS<br/>Caddy]
    V -- Tailscale --> N[Nova<br/>Caddy]
    N --> C[chat – Langara]
    N --> K[kamery – Langara]
    N --> F[files – Langara]
    N --> G[grafana – helios]
```

- Spojení navazuje **Nova směrem ven**, takže v simulátoru nemusí být otevřený žádný port a funguje to za jakýmkoli připojením.
- **VPS** (`caddy-vrane` v Tailscale) má veřejnou adresu, certifikáty HTTPS a **přihlašování**. Bez jména a hesla se zvenku nedostane nikdo.
- Na Nově se jen zvenku příchozí jméno (`chat.emmc.krausj.cz`) přepošle na stejnou aplikaci jako vnitřní `chat.emmc`. Viz [Nova](nova.md).

## Weby zvenku

| Adresa | Co to je |
|---|---|
| <https://chat.emmc.krausj.cz> | chat |
| <https://kamery.emmc.krausj.cz> | kamery (živý obraz) |
| <https://files.emmc.krausj.cz> | soubory (Filebrowser) |
| <https://grafana.emmc.krausj.cz> | Grafana |

Přihlašovací údaje pro VPS má správce. *(hesla sem nepiš)*

Přihlášení je jednoduché okno prohlížeče se jménem a heslem (HTTP Basic). Otevři web v běžném prohlížeči (Chrome, Firefox, Safari). Prohlížeče zabudované v jiných aplikacích okno často neukážou a zobrazí jen prázdnou stránku.

- Chat (ISSEM) používá Socket.io. Proxy na VPS musí propouštět WebSocket i s Basic Auth, jinak se nové zprávy zvenku neukážou bez ručního obnovení stránky (na EM26 se to muselo opravit).
- Filebrowser se zvenku ptá na heslo **dvakrát**: nejdřív VPS, pak sám Filebrowser.
- U kamer zvenku používej kvalitu **Nízká**, ať nebereš kapacitu skafandrům.

## Co musí fungovat

1. Internet v simulátoru (OPNsense → `WAN_GW` online).
2. Nova běží a je připojená do Tailscale (`tailscale status` na Nově ukazuje `caddy-vrane` jako *active*).
3. VPS a Caddy na něm běží.
4. Cílová aplikace běží (Langara nebo helios).

Když zvenku něco nejde, postupuj podle [Weby zvenku nejdou](../co-delat-kdyz/weby-zvenku.md).

## Přístup správců

Proxmox, OPNsense a SSH **nejsou** přes internet dostupné. Původní WireGuard VPN na OPNsense (viz [OPNsense](opnsense.md#vpn-wireguard)) bez veřejné IP funguje jen z místní sítě nad simulátorem. Pokud je potřeba spravovat simulátor zvenku, dá se na Nově v Tailscale zapnout oznamování sítě `10.20.0.0/24` (*subnet router*) jen pro účty správců.

## Známé problémy

- **Tailscale mezi Novou a VPS nejede napřímo, ale přes relay DERP ve Frankfurtu** (`tailscale status` na Nově ukazuje u `caddy-vrane` *relay "fra"*). Relay má omezenou propustnost, takže kamery a stahování souborů zvenku jsou pomalé. Příčina: OPNsense při odchodu do internetu mění zdrojový port (`tailscale netcheck` hlásí *MappingVariesByDestIP: true*). Oprava: v OPNsense *Firewall → NAT → Outbound* přepnout na *Hybrid* a přidat pravidlo pro zdroj `10.20.0.254`, UDP, se zaškrtnutým **Static port**. Pak na Nově `tailscale ping caddy-vrane` musí ukázat *via <adresa>* místo *via DERP*.
- Nova je v osobním tailnetu správce spolu s dalšími zařízeními. Doporučení: v Tailscale ACL povolit VPS jen port 80 Novy.
