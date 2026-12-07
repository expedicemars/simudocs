# Jak na Proxmox

Proxmox je program, ve kterém běží všechny servery simulátoru jako „virtuální stroje“. Přes jeho webovou stránku je můžeš zapnout, vypnout nebo restartovat. Nic přitom nerozbiješ.

## Otevření

1. Na počítači v síti velitelství otevři prohlížeč a napiš adresu **<https://10.20.0.2:8006>**.
2. Prohlížeč ukáže varování o zabezpečení (*„Vaše připojení není soukromé“*). To je v pořádku. Klikni na **Rozšířené** (Advanced) → **Pokračovat na 10.20.0.2**.
3. Přihlas se:
    - *User name*: `root`
    - *Realm*: **Linux PAM standard authentication**
    - heslo má správce sítě
4. Zavři okno *„No valid subscription“* tlačítkem **OK**. To je jen reklama, nic nevadí.

## Kde co je

Vlevo je strom: **Datacenter → pve →** a pod tím virtuální stroje s číslem a jménem.

| Stroj | Co dělá | Když nejede, nefunguje… |
|---|---|---|
| **100 (Cerberus)** | router a firewall (OPNsense) | **nic** – síť, internet, adresy |
| **107 (Centauri)** | Active Directory a DNS (jména `.emmc`) | přihlašování na počítače, jména jako `chat.emmc` |
| **102 (Langara)** | aplikační server, MQTT (skafandry, rover) | data a ovládání skafandrů a roveru |
| **103 (Nova)** | webová brána (chat, kamery, soubory, Grafana) | `chat.emmc`, `kamery.emmc`, `files.emmc`, `grafana.emmc` |
| **105 (helios)** | Grafana – přehledy a monitoring | Grafana |

Ostatní stroje (šedé) jsou testovací. Nespouštěj je.

## Jak poznám, že stroj běží

- **Zelená šipka** na ikoně = běží.
- **Šedá ikona** = vypnutý.

## Spuštění, restart, vypnutí

Klikni na stroj ve stromu, tlačítka jsou vpravo nahoře:

| Chci… | Klikni |
|---|---|
| zapnout vypnutý stroj | **Start** |
| restartovat běžící stroj | **Shutdown ▾ → Reboot** |
| stroj korektně vypnout | **Shutdown** |
| stroj natvrdo vypnout (když nereaguje ani po 5 minutách) | **Shutdown ▾ → Stop** |

Co stroj právě dělá, uvidíš v záložce **Console** (černá obrazovka jako u monitoru).

!!! tip "Kolik času mu dát"
    Linuxové stroje (Cerberus, Langara, Nova, helios) naběhnou za 1–3 minuty, Windows (Centauri) za 3–5 minut.

!!! warning "Nikdy nevypínej uzel `pve`"
    Klikem na **pve** a *Shutdown* bys vypnul celý server a s ním všechno. To dělej jen při balení simulátoru.
