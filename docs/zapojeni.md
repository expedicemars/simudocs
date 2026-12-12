# Zapojení a zapnutí


1. Připrav si server a sitove prvky (2 routery a repeater).
2. Zapoj kabely do konektorů
    - podle možnosti připojení k místni síti:
        + je kabel = ethernet mistni site <---> port eth1 na serveru
        + není kabel = repeater <---> port eth1 na serveru
    - posadka lan = router ..... port wan <---> port eth2 na serveru
    - EMMC lan = router ..... port wan <---> port na pridavne eth karte v serveru (ten nahore)
    - Napájecí kabel do zdroje 1, popřípadě 1 a 2.
3. Zapni server tlačítkem vepředu.
4. Na předním displeji serveru zmackni prostřední tlačítko a jed uplne doprava. tam 
zmáčkni tlacitko hide all. tim smažeš všechny nedůležité chyby.
5. Pokud jsi připojený přes repeater, musíš mu nastavit přes aplikaci tplink IP passthru a připojení na wifi
6. Pokračuj na [Zapnutí a pořadí startu](spusteni.md) a [Kontrolu po zapnutí](kontrola.md).

## WiFi zařízení (stav EM26)

| Zařízení | Model | Kde | Síť | SSID |
|---|---|---|---|---|
| Router posádky | TP-Link **Archer C80** | simulátor | posádka `10.30.0.…` (tablety, kamery, notebooky posádky, skafandry) | `EM Simulace` |
| Repeater posádky | TP-Link **TL-WA854RE** (správa aplikací TP-Link Tether) | koupelna / biolab | posádka (prodlužuje `EM Simulace`) | `EM Simulace_ext` |
| Router velitelství | starý TP-Link, 100 Mbit | EMMC | velitelství `10.20.0.…` (notebooky EMMC) | *(admin WiFi)* |
| Venkovní AP | záložní router / repeater v režimu AP | venku u vstupu, jen na EVA | posádka | `EM Simulace` (stejné heslo) |

Hesla k WiFi zná správce. *(hesla sem nepiš)*

- **Kabel ze serveru zapoj do modrého portu Archer C80.** Na EM26 to výrazně zlepšilo odezvu sítě (předtím ping až 10 s).
- **Notebooky EMMC patří na síť velitelství**, ne na `EM Simulace`. Jinak berou kapacitu kamerám a skafandrům.
- Síť posádky nesmí do internetu (zařizuje to [firewall na Cerberu](infrastruktura/opnsense.md#firewall-co-kdo-smi)). Ikona WiFi na tabletu může ukazovat „bez internetu“ i „připojeno“ – ověř to reálně otevřením webu.
- Router velitelství je nejslabší článek sítě: přetíží ho videohovory, konektor nemá západku a kabel vypadává, občas potřebuje restart. Na videohovory používej mobilní data. Viz [Síť je pomalá](co-delat-kdyz/sit-pomala.md).

### Venkovní WiFi na EVA

Skafandry venku potřebují signál `EM Simulace`. Před výstupem:

1. Vyveď ven dlouhý **modrý UTP kabel** a prodlužku (na EM26 vyšly s rezervou asi 1 m, trasu naplánuj předem).
2. Zapoj záložní router / repeater v **režimu AP** se **stejným SSID a heslem** jako router posádky. Skafandry se pak přepojí samy.
3. Ověř venku telefonem, že dostane adresu `10.30.0.…` a otevře <http://chat.emmc>.

!!! question "Ověřit porty"
    Podle Proxmoxu je síť **velitelství** na vestavěném portu **eth2** a síť **posádky** na **přídavné kartě**. Bod 2 výše tvrdí opak. Ověř na místě a oprav buď tento postup, nebo stránku [Proxmox](infrastruktura/proxmox.md#site).
