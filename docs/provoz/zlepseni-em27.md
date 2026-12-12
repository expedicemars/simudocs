# Co zlepšit do příštího roku (po EM26)

Vychází z komunikace orgů na Discordu (29. 11. – 12. 12. 2026) a z chatu posádky s EMMC (7. – 11. 12. 2026). Co se dá odškrtat před misí, je i v [Checklistu před simulací](pred-simulaci.md).

**Priorita:** 🔴 blokovalo experiment nebo provoz · 🟠 stálo hodiny času · 🟢 drobnost

## Největší poučení

1. **Všechen materiál a SW fyzicky vyzkoušet před misí.** Rover, SAMEL, Luminiscence a částečně Izolace DNA neproběhly kvůli chybějícímu nebo vadnému materiálu (SD moduly, lasery, UV LED, multimetr, mikrotyče). Udělat „generálku“ každého experimentu s tím, co opravdu pojede do simulátoru.
2. **Dokumentace pro posádku musí odpovídat realitě.** ECLSS v Průvodci neodpovídal ISSEM, zadání odkazovala na neexistující věci (MAT 3, změna frekvence, jahody, 11m ramena).
3. **Síť je úzké hrdlo.** Kamery a starý router velitelství dusily skafandry. Potřeba nový router velitelství a venkovní AP.
4. **Orgové na místě musí umět skafandry a ISSEM bez vzdáleného IT.**

## IT a síť

| | Co | Proč (EM26) |
|---|---|---|
| 🔴 | Vyměnit router velitelství (starý 100Mbit TP-Link) | přetěžoval se, kabel vypadával, restarty |
| 🔴 | Pořídit dedikované venkovní AP pro EVA a předem naplánovat kabel a prodlužku | řešilo se ad hoc před EVA, kabel vyšel s rezervou 1 m |
| 🟠 | Omezit datový tok kamer natrvalo (výchozí kvalita Nízká pro vzdálené, biolab kamera s pevnou adresou) | ping až 10 s, biolab kamera dostala `.200` místo `.116` |
| 🟠 | Opravit Grafanu a Soubory v adminu ISSEM, přepínání částí po přihlášení do `/admin` | nefungovalo během mise |
| 🟠 | Rozhraní skafandrů pod doménou (`skafandry.emmc`) a návod pro orgy | kyslík při nočním poplachu řešilo vzdálené IT |
| 🟢 | Napojit reálné CO₂ z Eylda do ISSEM | plán |
| 🟢 | Přidat přístup na GitHub do onboardingu orgů | GitHub teď drží většinu systémů |
| 🟢 | Pokračovat s AI podporou na Discordu (`@Cyborg jirka`) | dotazy v nepřítomnosti IT |

## Počítače posádky a SW

| | Co | Proč (EM26) |
|---|---|---|
| 🔴 | Ověřit funkční střihový SW na PC s funkčním zvukem, kodek HEVC, iPad na H.264 | Premiere nebyl, Filmcraft se sekal, v Movavi nešel zvuk, na PC s KDEnlive nešel zvuk |
| 🔴 | Předinstalovat MumblePortable na všechny NTB | instalovalo se během poplachu |
| 🟠 | Ovladače USBasp na všech PC, nahrát `datasheets.zip`, `OvladacRoveru.exe`, knihovnu BMP280 před startem | chyběly, vzdálené aktualizace |
| 🟠 | Opravit ukázkové kódy roveru (`WiFi.h`, kódování `TestSDKarta.ino`, I²C v `bmp280test.ino`) | posádka ztrácela čas |
| 🟢 | Hudba do videí v knihovně | chyběla |

## Skafandry a EVA (manuál MLP-02)

| | Co | Proč (EM26) |
|---|---|---|
| 🔴 | Doplnit SW skafandrů: Mumble (server, kanál EVA, PTT), checklist, Start EVA, bílé tlačítko, troubleshooting zvuku | posádka měla jen návod k oblékání |
| 🟠 | Odstranit nebo doplnit „návod ke změně frekvence při EVA“ | posádka ho opakovaně žádala, nikdo o něm nevěděl |
| 🟠 | Opravit náramek skafandru 2 | chyba, po checklistu nešel Start EVA |
| 🟠 | Do zadání EVA: vlajky, záznamové zařízení, procedura přetlakové komory | dotazy během mise |
| 🟢 | Ponechat bezpečnost dýchání barevně na začátku manuálu | doplněno na EM26 |
| 🟢 | Ponechat cvičný poplach den před EVA | osvědčilo se |

## Poplachy

| | Co | Proč (EM26) |
|---|---|---|
| 🟠 | Oxygenátor jasně popsat (malé okno ve výšce ~2 m, který ze dvou) a označit | posádka ho hledala u země a ve velitelském modulu |
| 🟠 | Vodicí lano celistvé, bez nářadí | kleště na laně zmátly posádku |
| 🟢 | Popis lokací do scénářů poplachů (šachta, CO₂ filtr) | viz [Poplachy a EVA](poplachy-eva.md#poplachy-z-em26-lokace) |

## Stopařův průvodce a harmonogram

| | Co | Proč (EM26) |
|---|---|---|
| 🔴 | Přepsat přílohu E (ECLSS) podle ISSEM: příkaz `tempres`, příkazy se píšou do terminálu M4, vyřadit LIDAR, He, CC valve, HPFT, LPFT, HPOT, LPOT | `tempres` chyběl, posádka se ptala na neexistující pojmy |
| 🟠 | Sladit čas večeře a cvičení v Průvodci a v harmonogramu EMMC | EMMC: 19–20 příprava + cvičení, 20–21 večeře. Posádka: 20–21 večeře + cvičení |
| 🟠 | Cvičení: 3× denně, vždy 1 cvik z každé skupiny B1–B5 | posádka nevěděla, jestli cvičit celý seznam |
| 🟢 | Ujasnit vitamíny | posádka je nemohla najít |
| 🟢 | Odstranit zmínku o telefonu u natáčení (jde jen o formát na výšku) | posádka telefony nemá |
| 🟢 | Pravidla odevzdávání: protokoly v PDF, popisky obrázků srozumitelné samy o sobě, zvětšení u nákresů, deníky v `.txt` s úvodem a závěrem dne, žádné obří soubory (rozpis 21 MB RAW), rozpracované práce na sdíleném disku, Instagram max. 20 fotek | časté dotazy, ztracená část protokolu ke Klinostatu |
| 🟢 | Číslování balíčků jídla do briefingu (`0.x` čaj a doplňky, `X.Y` den.jídlo, speciální balíčky) | dotazy |

## Zadání experimentů

### Inženýrské

| | Co | Proč (EM26) |
|---|---|---|
| 🔴 | **Rover:** otestovat celou sestavu, nové SD moduly a menší kartu, multimetr, rozhodnout o Hallově senzoru | SD moduly vadné z výroby, I²C nešla rozchodit, rover jel na EVA jen s motory |
| 🟠 | **Rover:** do návodu Last Will v PubSubClient, BOOT + RST, port USB vs. COM, pomalý překlad, baudrate 115200, USBasp | *doplněno do `experimenty/zdroje/rover.py`, je potřeba znovu sestavit PDF* |
| 🟢 | **Rover:** boční stínění radiace na zvážení posádky, materiál (šedé a hnědé kompozitní pláty), protokol max. 10 stran | dotazy |
| 🟢 | **Rover:** červená tečka na motoru = M+ | dotaz |
| 🟢 | **Zavlažování:** vzorec pro dobu chodu krokového motoru (200 kroků/ot.) | *doplněno do `experimenty/zdroje/zavlazovani_doc.py`* |
| 🟢 | **Klinostat (HW):** šablony navrhuje posádka, osa středem misky (~15 rpm), PWM regulátor v robobedně | dotazy |

### Fyzikální

| | Co | Proč (EM26) |
|---|---|---|
| 🔴 | **SAMEL:** fyzicky otestovat lasery a interferenci, dodat grafitové mikrotyče, přidat referenční obrázky interference | interference se nepodařila |
| 🔴 | **SAMEL:** na začátek zadání tučně, že **deska laserové diody je hotová v kufříku** a součástky slouží jen k popisu | hodiny hledání potenciometrů a 100nF kondenzátorů |
| 🟠 | **SAMEL:** popsat optické prvky v kufříku | polarizátor zaměněn za rozptylku |
| 🟠 | **SAMEL 3.3:** úloha jde v jakékoli vzdálenosti, ramena se zmenšují podle prostoru lodi | zadání odkazovalo na 1 AU a 11m ramena |
| 🟢 | **SAMEL:** *tienidlo* → stínítko, zdroje k teorii (f_obs = 2·f_orb, apocentrum, moment hybnosti), odevzdávat 2 menší protokoly | posádka se zasekla |
| 🟢 | **WIMP:** AMS je vně lodi, ovládá se jen programem v `Od EMMC/WIMP` | posádka hledala přístroj v lodi |

### Biologické

| | Co | Proč (EM26) |
|---|---|---|
| 🔴 | **Luminiscence:** UV LED 365 nm do materiálu a ověřit | byly jen modré LED, experiment neproběhl |
| 🟠 | **Izolace DNA:** banán místo jahod, Betadine jako Lugolův roztok, chlazení ethanolu bez mrazáku, tipy k postupu (vysrážení ~1 h, nepěnit, po přidání alkoholu nemíchat) | 3 ze 4 pokusů selhaly |
| 🟠 | **Bio-popularizace:** zadat jednoznačně jménem, 2 samostatné protokoly | posádka začala o 2 dny později |
| 🟠 | **Hnojení:** ověřit substrát a zalévání, sjednotit hnojivo se zadáním | všechny bazalky uhynuly |
| 🟢 | **Osmotická hodnota:** krycí sklíčka do bioskladu, kontroly ve vodě v triplikátu | sklíčka chyběla |
| 🟢 | **Klinostat (bio):** stabilní teplota a světlo, ne u studených dveří ani pod umyvadlem, záloha na vlhké vatě | řeřicha klíčila ~2 dny |

### Konstruktérské a výstupové

| | Co | Proč (EM26) |
|---|---|---|
| 🟠 | **TMA-04 / MAT 3:** odstranit odkaz na neexistující „MAT 3/výstup protokol“, důrazněji zadat odběr rozmanitých vzorků před EVA | málo vzorků |
| 🟢 | **Výstupové vybavení:** měřicí kolíky 1 + 1, stupnice 10 cm. Protokol až po EVA s fotkami a zhodnocením použití | dotazy |

## Logistika a prostory

| | Co | Proč (EM26) |
|---|---|---|
| 🟠 | Opravit postele (prkno, vruty) | postel se propadla |
| 🟠 | Zkontrolovat zámek koupelny / biolabu | zasekl se, materiál nedostupný |
| 🟢 | Vlastní šedá dvířka na skříňky, uložit ve Vyškově | šedý papír nejde sehnat |
| 🟢 | Zredukovat bio na 1 bednu, nebrat reflektory, promítačku, nevarnou konvici | viz [balení](pred-simulaci.md#baleni) |
| 🟢 | Doplnit odměrný válec do inventáře | 1 rozbitý |
| 🟢 | Opravit vypadávající světlo v řídicím modulu | pátek před přistáním |
| 🟢 | Předem posádce napsat, že jídla je dost | vezli zbytečně moc vlastního jídla |
| 🟢 | Výstupy pro sociální sítě předávat dedikovanému orgovi mimo EMMC | zdržovalo EMMC |

## Rozpory, které je potřeba vyjasnit

- **Kamera `10.30.0.114`:** Discord ji uvádí jako „hlavní místnost“, OPNsense a Langara jako „sprcha“. Ověřit a sjednotit.
- **Adobe Premiere:** orgové počítali s Premiere (Artcraft verze), posádka ho na PC nenašla. Zjistit, co bylo nainstalované, a sepsat seznam SW na PC.
- **Zadání Izolace DNA:** posádka měla pocit, že ho na začátku nedostala. Zavést potvrzení přijetí zadání.
