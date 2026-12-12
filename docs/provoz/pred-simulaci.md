# Checklist před simulací

Co připravit a **fyzicky vyzkoušet** před příjezdem posádky. Seznam vznikl z toho, co na EM26 chybělo nebo nefungovalo. Odškrtávej postupně, nejlépe týden předem, technické body ještě jednou na místě.

## Síť a server

- [ ] Server zapojený a zkontrolovaný podle [Kontroly po zapnutí](../kontrola.md)
- [ ] Kabel ze serveru v **modrém portu** Archer C80, notebooky EMMC na síti velitelství ([Zapojení](../zapojeni.md#wifi-zarizeni-stav-em26))
- [ ] Síť posádky **nemá internet**, ale chodí kamery a weby `.emmc` (vyzkoušet na tabletu otevřením webu, ikoně WiFi nevěřit)
- [ ] Repeater v biolabu (`EM Simulace_ext`) a biolab kamera mají správnou adresu `10.30.0.116`
- [ ] Venkovní AP pro EVA: kabel, prodlužka a router v režimu AP nachystané, trasa změřená ([postup](../zapojeni.md#venkovni-wifi-na-eva))
- [ ] Přístup zvenku (`*.emmc.krausj.cz`) funguje, chat se zvenku aktualizuje sám bez obnovení stránky
- [ ] Noví orgové mají přístup do **GitHub organizace** (ISSEM, simudocs, intranet, Eyldo, SW skafandrů, zadání)

## ISSEM a ECLSS

- [ ] Zapnuté potřebné moduly (Dokumentace, Chat, Blízká tělesa, ECLSS, Soubory)
- [ ] **Příloha E Stopařova průvodce** odpovídá modulu ECLSS: všechny opravné příkazy (`stlpot`, `repogo:true`, `tempres`, `stlh2s`, `setpsm:false`), bez starých pojmů (LIDAR, He, CC valve, HPFT, LPFT, HPOT)
- [ ] Každý org si vyzkoušel přihlášení do `/admin` a vyvolání a opravu jedné poruchy
- [ ] Orgové vědí, že během alarmu posádka ECLSS neopraví ([ECLSS](poplachy-eva.md#eclss))

## Skafandry a hlas

- [ ] Všechny skafandry projdou checklistem a **Start EVA** (na EM26 nešel náramek skafandru 2)
- [ ] Každá hlídka umí v rozhraní skafandrů nastavit čas kyslíku ([postup](poplachy-eva.md#rozhrani-skafandru-kyslik))
- [ ] `MumblePortable` nainstalovaný na **všech** noteboocích, vyzkoušený hovor se skafandrem v kanálu EVA
- [ ] Manuál MLP-02 obsahuje Mumble, checklist a Start EVA, troubleshooting zvuku. Bez požadavku na „změnu frekvence při EVA“ (nikdo nevěděl, co to je)

## Počítače posádky

- [ ] Účet posádky a sdílené složky `Programy`, `Posádka`, `EMMC` dostupné na všech NTB
- [ ] **Střih videa**: na PC se **zapojeným a funkčním zvukem** (ne na PC připojeném k alarmu) je vyzkoušený editor (KDEnlive nebo CapCut). Ověřit, co je opravdu nainstalované (Premiere na EM26 nebyl, i když se s ním počítalo)
- [ ] Kodek **HEVC** na všech Windows PC
- [ ] iPad: *Nastavení → Fotoaparát → Formáty → Nejkompatibilnější* (H.264)
- [ ] V knihovně je hudba použitelná do videí
- [ ] Arduino IDE s deskami ESP32 (Espressif), knihovny `Adafruit BMP280`, `DHT sensor library`, `PubSubClient`. Ovladače **USBasp** na všech PC (na `msi` chyběly). Thonny a VS Code
- [ ] Ve sdílených souborech je `datasheets.zip` (včetně BMP280), `OvladacRoveru.exe` a podklady k roveru
- [ ] Všechny ukázkové kódy přeložené na skutečném HW (v EM26: `ESP8266WiFi.h` místo `WiFi.h` v příkladu PubSubClient, chyba kódování v `TestSDKarta.ino`, SPI piny v `bmp280test.ino`). Soubory uložené v UTF-8 bez znaků z Linuxu
- [ ] Program pro AMS (WIMP) ve složce `Od EMMC/WIMP`

## Materiál na experimenty (fyzicky vyzkoušet)

- [ ] **Rover**: celá sestava zapojená a otestovaná – SD modul s menší kartou (oba moduly z EM26 byly vadné z výroby), BMP280 přes I²C a převodník úrovní, ESP32-S3 přes MQTT, motory z USB-C PD na 12 V
- [ ] **Multimetr** v robobedně
- [ ] Hallův senzor `TLE4905L` – buď koupit, nebo vyřadit ze zadání
- [ ] **Klinostat**: PWM regulátor v robobedně
- [ ] **SAMEL**: lasery fungují a s drátkem i Michelsonovým interferometrem jde **reálně dosáhnout interference**. Grafitové mikrotyče 0,3 mm, potenciometry, kondenzátory 100 nF (`104`). Optické prvky v kufříku popsané
- [ ] **Luminiscence**: 5mm **UV LED 365 nm** (ne modré ~460 nm), vyzkoušené
- [ ] **Izolace DNA**: banány (nebo upravit zadání), Betadine, ethanol a jak ho chladit (mrazák není)
- [ ] **Biosklad**: krycí sklíčka, sůl, odměrné válce (1 se rozbil)
- [ ] **Hnojení**: substrát a zalévání ověřené (bazalkám na EM26 uhnily kořínky), hnojivo odpovídá zadání
- [ ] **Výstupové vybavení**: měřicí kolíky 1 + 1 záložní se stupnicí 10 cm
- [ ] 3D tiskárna **MK4** (MK3 v simulátoru nefungovala)

## Prostory

- [ ] Opravené postele (prasklé boční prkno v simulátoru, třetí postel venku)
- [ ] Zámek koupelny / biolabu nedrhne (na EM26 se zasekl a zablokoval půlku materiálu)
- [ ] Světlo v řídicím modulu nevypadává
- [ ] Vyfocený původní stav skříní
- [ ] Šedá dvířka na skříňky (přeměřit panty), uložená na hvězdárně ve Vyškově
- [ ] Vodicí lano k oxygenátoru celistvé, nic na něm nevisí

## Balení

**Brát:** 3 monitory (2 + 1), iPad + USB-A kabel, 2 pájky s příslušenstvím, 2× baterie CR2032, velká sluchátka pro noční hlídku, rýžovar, 1 rychlovarná konvice, misky, džbány, 3 balení čaje, 48 balíčků Express Menu, cvičební guma + overball, materiál na prak (gumičky, izolepy, brčka, kolíčky), obálky, papíry, psací potřeby, lékárnička, **pevné pytle** na osobní věci, bio v 1 bedně + mikroskop zvlášť, 1 plná střička destilky.

**Nebrat:** nevarnou konvici, 2 velké reflektory, víc než 1 kg mouky, vlastní promítačku, velký kanystr destilky, žiletky.

- [ ] Protokoly vytištěné předem (do středy / pátku před příjezdem)
- [ ] Posádce předem napsat, že jídla je dost (nemusí vozit vlastní)
