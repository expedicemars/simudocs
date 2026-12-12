# Provoz EMMC a noční hlídky

## Kde co je

| Co | Uvnitř | Zvenku |
|---|---|---|
| ISSEM (chat, admin) | <http://chat.emmc>, admin `/admin` | <https://chat.emmc.krausj.cz> |
| Kamery | <http://kamery.emmc> | <https://kamery.emmc.krausj.cz> |
| Soubory | <http://files.emmc> | <https://files.emmc.krausj.cz> |
| Grafana | <http://grafana.emmc> | <https://grafana.emmc.krausj.cz> |
| Rozhraní skafandrů | <http://10.20.0.11:8080> | – |

Přihlašovací údaje (VPS, admin ISSEM) má správce. *(hesla sem nepiš)* Jak funguje přístup zvenku: [Vzdálený přístup](../infrastruktura/vzdaleny-pristup.md).

Sdílené složky: `EMMC`, `posadka`, `programy` (Filebrowser i `\\centauri\…`). Psychobalíčky jsou v `EMMC/od emmc/psychobalíčky`.

## Kamery

- IP kamery: `10.30.0.114` a `10.30.0.116` (biolab). Sledují se jen přes <http://kamery.emmc>, jejich vlastní web potřebuje starý plugin.
- **Orgové používají kvalitu Nízká**, při poplachu nebo EVA biolab kameru odpojí úplně.
- Pohyblivá kamera **Xiaomi** nad hlavním stolem se sdílí v aplikaci **Xiaomi Home**: org si založí účet a pošle své Xiaomi ID (*Profil → jméno → jméno → Xiaomi účet ID*) správci, který ho přidá do „rodiny“. Síť zatěžuje méně než IP kamery.
- Zvuk kamer byl ve výchozím stavu moc tichý, gain se zvedal na serveru.
- Posádka biolab kameru při sprchování odpojuje. Hlídka hlídá, aby ji zase zapojila.

## Noční hlídky

- Rozpis směn posádky a pokyny pro hlídky jsou v harmonogramu simulace (list *Noční info* / *noční směny*).
- Předávání směn ve **23:00, 03:00 a 07:00** s krátkým shrnutím rozdělaných protokolů a otevřených dotazů posádky.
- Hlídka hlídá, aby posádka pustila **Kosmo včas** a ve **23:00 šla spát** (posádka má tendenci odkládat).
- Hrací karty pod dohledem hlídek jsou v pořádku.
- Na noční hlídku jsou potřeba velká sluchátka (Mumble, kamery).

## Komunikace s posádkou

- Zadání posílej **jednoznačně a s názvem experimentu**. Na EM26 posádka nepoznala, že „popularizační experimenty“ znamená bio-popularizaci (Izolace DNA + Luminiscence), a začala až o dva dny později. U každého zadání si nech potvrdit, že ho posádka dostala.
- Výstupy pro sociální sítě (deníky, fotky) předávej dedikovanému orgovi mimo EMMC.

## Po misi

- Složku EMMC archivuj na **MEGA**.
- Analýza chatu: <https://intranet.expedice-mars.eu/admin/dashboard>.
- Videa sdílej posádce přes neveřejné YouTube, výběr fotek přes Google Photos.
- Před přistáním: poslat posádce orientační otázky pro ČT, vybrat reprezentanta pro živý vstup do ČRo. Po debriefu vrátit mobily a zpřístupnit celou složku EMMC a obsah simulačních SD karet.
- Před reorganizací skříní vždy vyfotit původní stav, ať jde na konci uklidit.
