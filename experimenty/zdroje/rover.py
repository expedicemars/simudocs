import json
import sys

from builder import Doc
from common import IMG, bts_popis, obecne_zasady, pd_modul

template, out, pagemap = sys.argv[1], sys.argv[2], sys.argv[3]
pm = json.load(open(pagemap)) if pagemap != "-" else {}

d = Doc(template, "Rover")
d.toc(pm)


def nxt(k=1):
    """Číslo k-tého následujícího obrázku (pro odkazy „obr. N“ v textu)."""
    return d.fig_no + k


# ------------------------------------------------------------------ Úvod
d.h(1, "Úvod")
d.para("Vaším cílem je sestavit kolový rover (robotické vozidlo na kolech), který vypustíte na povrch Marsu. "
       "Rover budete řídit ze skafandru, při testování v lodi také z iPadu. Zároveň budete "
       "pomocí několika senzorů měřit teplotu, vlhkost, atmosférický tlak, přítomnost silného magnetického pole "
       "a relativní intenzitu osvětlení. Naměřené údaje se ukládají na paměťovou kartu, následně je převedete do grafů "
       "a vyhodnotíte, jaké podmínky na povrchu panují. Výsledky porovnáte s údaji naměřenými v kosmické lodi "
       "a vyhodnotíte rozdíl mezi údaji z paluby a z povrchu.")
d.para("Experiment se skládá ze tří částí: mechanické konstrukce (kapitola 1), elektroniky (kapitola 2) a programu "
       "(kapitola 3). K dispozici máte notebook, na kterém najdete potřebnou dokumentaci (datasheety) a programy "
       "pro sestavení a oživení roveru.")

# ------------------------------------------------------------------ 1. Mechanika
d.h(1, "1. Mechanická konstrukce")
d.para("K sestavení mechanické konstrukce roveru použijte robustní mechanické součástky. Pokuste se zjistit nebo "
       "odhadnout co nejvíce informací o povrchu Marsu a podle toho přizpůsobte konstrukci. Zajistěte, aby všechny "
       "části roveru byly řádně a pevně upevněné, a dotáhněte každý šroubek, aby žádná součástka nezůstala na povrchu "
       "Marsu. Neváhejte postavit velmi robustní a dobře vypadající konstrukci, která bude svou odolností připomínat "
       "tank. Nezapomeňte ochránit spodní i horní část roveru proti vniknutí mechanických nečistot. Horní část chraňte "
       "vhodnou fólií proti radiaci. Kryt roveru můžete vytisknout na 3D tiskárně.")
d.para("U kolového podvozku dbejte na důkladnou geometrii konstrukce, protože může být rozhodující pro funkčnost "
       "pohonu. Vlastnosti roveru důkladně otestujte v kosmické lodi a zkuste nasimulovat různé situace. Především "
       "si ověřte ovládání motorů a stabilitu konstrukce při prudkém otáčení, při jízdě po různých površích a při "
       "překonávání překážek. Testy proveďte tak, aby se minimalizovalo riziko, že rover navždy zůstane na povrchu Marsu.")
d.para("Rover pohánějí **čtyři stejnosměrné motory s převodovkou 25GA-370 (12 V)**. Motory pevně přišroubujte "
       "k podvozku pomocí držáků a kola pevně připevněte na hřídele motorů. Na obr. " + str(nxt()) + " je pro inspiraci "
       "otestovaný kolový podvozek z dřívějška – není nijak zvlášť vyztužený (i geometrie by se dala vylepšit) "
       "a je osazený jinou verzí motorů (žluté motory TT) a jinými moduly než letos.")
d.figure(IMG["podvozek"], "Ukázka funkčního podvozku z dřívějška s jinou verzí motorů a modulů – pro inspiraci.", 10)
d.para("Na mechanickou konstrukci dále připevníte elektroniku a senzory, které jsou popsané v kapitole 2. "
       "Na roveru je potřeba umístit **powerbanku** (napájí motory i elektroniku), mikrokontrolér "
       "**ESP32-S3** pro ovládání roveru, mikrokontrolér **Arduino Uno** pro zpracování údajů ze senzorů, "
       "senzory, **dva H-můstky BTS7960B** a **čtyři motory**.")

# ------------------------------------------------------------------ 2. Elektronika
d.h(1, "2. Elektronika", new_page=True)
d.para("Při zapojování elektroniky dávejte extrémní pozor a zapojujte jednotlivé komponenty přesně podle schémat. "
       "Hrozí riziko, že nevhodným připojením nebo upevněním zkratujete powerbanku nebo zničíte jednotlivé moduly "
       "a senzory. Při zapojování na nepájivém kontaktním poli mějte na paměti vzájemné propojení dírek, aby nedošlo "
       "k nežádoucímu zkratu.")
d.para("Celé elektronické zapojení je rozdělené do dvou samostatných obvodů. První obvod (obr. " + str(nxt()) + ") "
       "zajišťuje pohyb roveru a bezdrátovou komunikaci: mikrokontrolér ESP32-S3 ovládá dva H-můstky BTS7960B, každý z nich řídí "
       "dva motory na jedné straně roveru. Motory jsou napájené 12 V z výstupu USB-C powerbanky přes modul USB-C PD, "
       "ESP32-S3 je napájené 5 V z výstupu USB-A powerbanky.")
d.figure(IMG["rover_pohon"], "Schéma obvodu pro ovládání roveru – ESP32-S3, H-můstky BTS7960B, motory a napájení. "
         "Každá čára ve schématu znamená jeden vodič.", 16)
d.para("Druhý obvod (obr. " + str(nxt()) + ") zajišťuje zpracování údajů ze senzorů a jejich zápis na paměťovou "
       "kartu. Senzory jsou připojené k Arduinu Uno, senzor tlaku BMP280 přes převodník logických úrovní. Napájecí "
       "lišty (GND, 5 V, 3,3 V) odpovídají okrajovým řadám nepájivého pole a napájí je Arduino. Arduino je napájené "
       "z druhého výstupu USB-C powerbanky kabelem USB-C – USB-B. Pokud to vaše powerbanka nedovolí, napájí se "
       "Arduino z modulu USB-C PD přes pin VIN (viz podkapitola Napájení).")
d.figure(IMG["rover_senzory"], "Schéma zapojení senzorů a modulu microSD karty k Arduinu Uno. "
         "Každá čára ve schématu znamená jeden vodič.", 16)
d.para("Následující podkapitoly popisují jednotlivé části podrobněji. Při zapojování se vždy držte obr. 2 a 3. "
       "Oba obvody jsou jinak samostatné – sdílejí jen powerbanku, každý mikrokontrolér má vlastní napájecí kabel.")

obecne_zasady(d, level=2)

d.h(2, "Napájení")
d.para("Celý rover napájí **jedna powerbanka se třemi výstupy**: jedním USB-A (5 V) a dvěma USB-C s podporou "
       "USB-C PD. Každý výstup napájí jednu část roveru:")
d.bullets([
    "**Výstup USB-C 1 – motory.** Připojuje se kabelem USB-C – USB-C do malého modulu USB-C PD, který si "
    "od powerbanky vyžádá napětí **12 V** a přivede ho na svorky B+ a B− obou H-můstků.",
    "**Výstup USB-A – ESP32-S3.** Napájí ESP32-S3 napětím 5 V kabelem USB-A – USB-C.",
    "**Výstup USB-C 2 – Arduino Uno.** Napájí Arduino napětím 5 V kabelem USB-C – USB-B. Kabel si od powerbanky "
    "vyšší napětí nevyžádá, takže z výstupu jde jen 5 V.",
])
d.para("Některé powerbanky při připojení více spotřebičů přepnou všechny výstupy na 5 V a vyšší napětí přes "
       "USB-C PD pak nedodají. Proto připojujte v tomto pořadí: nejdřív ESP32-S3 a Arduino, **modul USB-C PD až nakonec**. "
       "Potom změřte multimetrem napětí na svorkovnici modulu (viz podkapitola o modulu USB-C PD níže). Musí být 12 V.")
d.para("Pokud na modulu naměříte jen 5 V, i když jsou přepínače nastavené správně a kabel funguje, powerbanka "
       "neumí dávat 12 V při obsazeném druhém výstupu USB-C. Pak **odpojte kabel USB-C – USB-B od Arduina** a napájejte "
       "Arduino z modulu USB-C PD:")
d.bullets([
    "kladný pól svorkovnice modulu (VBUS, 12 V) připojte na pin **VIN** Arduina (vodič na svorce společně s vodičem "
    "k H-můstkům),",
    "záporný pól svorkovnice modulu (GND) připojte na pin **GND** Arduina,",
    "znovu připojte modul USB-C PD a ověřte multimetrem, že je na svorkovnici 12 V.",
])
d.note("**Pozor:** 12 V z modulu USB-C PD připojujte na Arduinu **jen na pin VIN**, nikdy na pin 5V nebo 3.3V – "
       "Arduino byste zničili. Pin VIN snese 7–12 V a Arduino si z něj samo vyrobí 5 V. Při napájení přes VIN "
       "nenechávejte zapojený kabel USB-C – USB-B z powerbanky. Program do Arduina můžete nahrávat z notebooku i tehdy, "
       "když je napájené přes VIN.")
d.para("Výstup USB-C pro motory dodá nejvýše 3 A. Pokud se rover zasekne, motory odebírají velký proud a powerbanka "
       "se může ochranou vypnout – protože je jen jedna, vypne se i ESP32-S3 a Arduino. V takovém případě powerbanku "
       "odpojte a znovu připojte (opět v pořadí výše) a zkontrolujte, že se měření na microSD kartu znovu rozběhlo.")
d.para("Šetřete powerbanku a nenechávejte zařízení zbytečně zapnuté, když ho nepoužíváte. Dávejte pozor, aby "
       "nedošlo ke zkratu výstupu modulu USB-C PD.")
pd_modul(d, level=3)

d.h(2, "Řídicí jednotky")
d.para("Mozkem roveru jsou dva mikrokontroléry: **ESP32-S3** a **Arduino Uno**. ESP32-S3 přijímá bezdrátově příkazy "
       "k jízdě a podle nich ovládá motory přes H-můstky. Rover lze **řídit ze skafandru** během výstupu na povrch, "
       "při testování v lodi také **z iPadu** (viz kapitola Ovládání). Arduino Uno zpracovává signály ze senzorů "
       "a ukládá naměřené údaje na microSD kartu. Oba mikrokontroléry jsou napájené z powerbanky (ESP32-S3 z výstupu "
       "USB-A, Arduino Uno z druhého výstupu USB-C, případně přes VIN z modulu USB-C PD). Každý mikrokontrolér má "
       "samostatný obvod nezávislý na druhém. "
       "Popis pinů obou desek je na obr. " + str(nxt()) + " a " + str(nxt(2)) + ".")
d.note("**Pozor:** ESP32-S3 pracuje s logickou úrovní **3,3 V**. Na jeho piny nikdy nepřivádějte 5 V – zničili byste ho. "
       "Program do ESP32-S3 nahrávejte přes USB-C konektor označený COM.")
d.figure(IMG["esp32"], "Rozložení pinů vývojového modulu ESP32-S3 (N16R8). Barevně jsou zvýrazněné piny "
         "použité v roveru.", 12.5)
d.figure(IMG["uno_pinout"], "Rozložení pinů Arduina Uno.", 13)

d.h(2, "H-můstek BTS7960B")
bts_popis(d)
d.para("Rover má čtyři motory, ale jen dva H-můstky. Každý můstek proto řídí **jednu stranu roveru**: dva motory "
       "na levé straně jsou zapojené paralelně na levý můstek a dva motory na pravé straně na pravý můstek. Rover tak "
       "zatáčí jako tank – jedna strana jede dopředu a druhá dozadu. Pokud se po zapojení některý motor točí opačně než "
       "druhý motor na stejné straně, prohoďte jeho dva vodiče na svorkách M+ a M−.")
d.para("Logiku obou můstků (VCC, R_EN, L_EN) napájejte z pinu **3V3** ESP32-S3 – logické úrovně pak přesně odpovídají "
       "výstupům ESP32-S3. Nezapomeňte propojit GND ESP32-S3 s piny GND obou můstků. Ovládací piny jsou zapojené takto: "
       "GPIO4 → RPWM levého můstku, GPIO5 → LPWM levého můstku, GPIO6 → RPWM pravého můstku, GPIO7 → LPWM pravého "
       "můstku. Logiku ovládání ukazuje tabulka.")
d.table(["Pohyb", "Levý RPWM\n(GPIO4)", "Levý LPWM\n(GPIO5)", "Pravý RPWM\n(GPIO6)", "Pravý LPWM\n(GPIO7)"],
        [["Stop", "0", "0", "0", "0"],
         ["Dopředu", "1", "0", "1", "0"],
         ["Dozadu", "0", "1", "0", "1"],
         ["Doleva", "0", "1", "1", "0"],
         ["Doprava", "1", "0", "0", "1"]],
        widths=[3, 2.8, 2.8, 2.8, 2.8])
d.table_caption("Logika ovládání motorů – vstupy H-můstků (1 = PWM signál nebo log. 1, 0 = log. 0). Směr „dopředu“ "
                "závisí na tom, jak jsou připojené vodiče motorů.")

d.h(2, "Ovládání")
d.para("Ovládání roveru zajišťuje mikrokontrolér ESP32-S3. Rover lze řídit dvěma způsoby:")
d.bullets([
    "**Ze skafandru** – při výstupu na povrch Marsu posílá ovladač skafandru příkazy k jízdě přes server MQTT "
    "stanice a ESP32-S3 je převádí na signály pro H-můstky.",
    "**Z iPadu** – pro testování v lodi. ESP32-S3 vytváří webové rozhraní pro ovládání roveru (obr. " + str(nxt()) + "). "
    "Připojte iPad k WiFi síti roveru (SSID: ExpediceMarsRover), ve webovém prohlížeči otevřete adresu 192.168.4.1 "
    "a ovládejte motory tlačítky. Pokud se spojení nenaváže, připojení a načtení stránky opakujte.",
])
d.figure(IMG["web"], "Webové rozhraní pro ovládání roveru z iPadu.", 8)
d.para("Ovládání je založené na načítání adresy s parametrem, podle kterého ESP32-S3 nastaví H-můstky. Rychlost "
       "a odezva řízení závisí na načtení stránky, zpracování a přijetí parametru. To může způsobit časové zpoždění "
       "nebo nepřijetí příkazu. V takovém případě volbu směru zopakujte.")

d.h(2, "Senzory")
d.para("K získání informací o okolním světě potřebujete senzory. Ty převádějí fyzikální veličiny na elektrické, "
       "které lze následně snadno zpracovat. Údaje ze senzorů zpracovává Arduino Uno. Senzory je potřeba zapojit "
       "přesně podle schématu, protože v programu jsou pro ně pevně nastavené piny.")
d.para("K dispozici máte fotorezistor PGM5549, Hallův senzor TLE4905L, modul BMP280 měřící atmosférický tlak "
       "a teplotu (připojuje se přes převodník logických úrovní) a senzor AM2302 měřící teplotu a vlhkost. Podrobnější popis jednotlivých senzorů je v následujících "
       "podkapitolách. Potřebnou dokumentaci najdete na notebooku k roveru ve složce Rover/Datasheets.")

d.h(3, "Fotorezistor")
d.para("Fotorezistor funguje jako proměnný elektrický odpor. Velikost jeho odporu je nepřímo úměrná intenzitě "
       "osvětlení: čím více světla na senzor dopadá, tím menší je jeho odpor (vodivost roste).")
d.para("Fotorezistor zapojte do série s rezistorem 10 kΩ: jeden vývod fotorezistoru připojte na 5 V, druhý na rezistor, "
       "jehož druhý konec připojte na GND. Spoj mezi fotorezistorem a rezistorem připojte na analogový vstup **A3**. "
       "Arduino tento vstup převádí na číslo v rozsahu 0 až 1023 – dostanete tak relativní hodnotu intenzity světla, "
       "kde 0 představuje tmu a 1023 maximální intenzitu.")
d.figure(IMG["ldr"], "Fotorezistor PGM5549 (GL5549).", 5)

d.h(3, "Hallův senzor")
d.para("Jde o integrovaný obvod, který využívá Hallův jev k měření magnetické indukce. Senzor TLE4905L funguje jen "
       "digitálně – rozlišuje pouze dva stavy podle toho, zda magnetická indukce překročila určitou hraniční hodnotu. "
       "Ta je řádově v jednotkách až desítkách militesla (mT), přesné hodnoty najdete v datasheetu. Magnetická indukce "
       "Země je přitom jen v řádu desítek mikrotesla. Senzor tedy reaguje pouze na poměrně silná magnetická pole, "
       "která v přírodě nejsou běžná – informace z něj vám řekne jen to, zda se v jeho okolí nachází něco výrazně "
       "magnetického.")
d.para("Vyzkoušejte si funkci senzoru pomocí magnetu, abyste věděli, kdy senzor reaguje. Důležitá je jeho orientace "
       "a pól magnetu – to, jak má být senzor natočený, je popsané v datasheetu.")
d.para("Senzor má tři nožičky: **VS** (napájení 5 V), **GND** a výstup **Q**. Výstup zapojte do digitálního vstupu "
       "**D2** a přes rezistor 10 kΩ ho připojte na 5 V (tzv. pull-up). Když senzor zaznamená magnetické pole, "
       "výstup přejde do log. 0.")
d.figure(IMG["tle"], "Hallův senzor TLE4905L.", 3.5)

d.h(3, "Senzor atmosférického tlaku")
d.para("Senzor atmosférického tlaku představuje samostatný modul **BMP280** (fialová destička), který komunikuje "
       "s mikrokontrolérem přes sběrnici I²C. V programu je zahrnutá knihovna, která naměřené údaje zpracovává. "
       "Výstupem je hodnota statického atmosférického tlaku v hektopascalech (hPa) a teplota. Program také přepočítává "
       "tlak na nadmořskou výšku – vychází přitom z tlaku 1013,25 hPa na hladině moře.")
d.note("**Pozor:** modul BMP280 pracuje s napětím **3,3 V** – napájení i datové vodiče. Arduino Uno ale používá "
       "logickou úroveň **5 V**, proto se BMP280 připojuje přes **převodník logických úrovní**. Pin VCC připojte "
       "na 3,3 V, **nikdy ne na 5 V**, a vodiče SCL a SDA nikdy nespojujte s Arduinem napřímo.")
d.para("Pin **VCC** připojte na 3,3 V, **GND** na zem, pin **CSB** na 3,3 V (zvolí komunikaci I²C) a pin **SDO** "
       "na GND (I²C adresa 0x76). Piny **SCL** a **SDA** připojte přes převodník úrovní – viz níže.")
d.figure(IMG["bmp280"], "Modul senzoru atmosférického tlaku BMP280.", 7)
d.para("**Převodník logických úrovní** (obousměrný, 4 kanály) převádí signály mezi stranou 3,3 V (piny **LV**) "
       "a stranou 5 V (piny **HV**). Každý kanál propojuje pin LVx s pinem HVx. Zapojte ho takto (obr. 3):")
d.bullets([
    "**LV** na 3,3 V, **HV** na 5 V, **GND** na zem (stačí jeden z pinů GND, uvnitř jsou propojené).",
    "**SCL** BMP280 na **LV3**, **HV3** na pin **SCL** Arduina (A5).",
    "**SDA** BMP280 na **LV4**, **HV4** na pin **SDA** Arduina (A4).",
    "Kanály 1 a 2 (LV1/HV1, LV2/HV2) zůstanou nezapojené.",
])

d.h(3, "Senzor teploty a vlhkosti")
d.para("K měření teploty a vlhkosti vzduchu slouží senzor **AM2302** (tento název je napsaný na jeho pouzdře). "
       "Uvnitř je čip DHT22, proto se mu v programech a knihovnách říká DHT22. Senzor komunikuje s mikrokontrolérem "
       "po jednom datovém vodiči. V programu je zahrnutá knihovna pro zpracování naměřených údajů; výstupem je teplota "
       "ve stupních Celsia a relativní vlhkost v procentech.")
d.para("Napájecí vodiče senzoru připojte na 5 V a GND a datový vodič na digitální vstup **D3**. Mezi datový vodič "
       "a 5 V zapojte rezistor 10 kΩ (pull-up). Pořadí a barvy vodičů ověřte podle popisu na senzoru nebo v datasheetu.")
d.figure(IMG["am2302"], "Senzor teploty a vlhkosti AM2302 (DHT22).", 4)

d.h(3, "Modul microSD karty")
d.para("Naměřené údaje ze všech senzorů se ukládají na microSD kartu (naformátovanou na FAT32). K tomu slouží "
       "modul čtečky microSD karet. Pro správnou komunikaci se držte schématu zapojení senzorů. Formát zápisu "
       "je definovaný v programu Arduina Uno.")
d.para("Pin **VCC** připojte na 5 V a **GND** na zem. Pin **CS** připojte na digitální pin **D4**, **SCK** na **D13**, "
       "**MOSI** na **D11** a **MISO** na **D12**.")
d.figure(IMG["microsd"], "Modul čtečky microSD karet.", 4.5)

# ------------------------------------------------------------------ 3. Program
d.h(1, "3. Notebook a program", new_page=True)
d.para("Na palubním notebooku máte na ploše složku „Rover“, ve které jsou uložené programy pro oba mikrokontroléry "
       "a složka s datasheety. Program pro Arduino Uno čte signály ze senzorů, zapisuje naměřené údaje na microSD kartu "
       "a zároveň je vypisuje do sériové konzole. Program pro ESP32-S3 vytváří WiFi síť a webové rozhraní pro ovládání "
       "roveru a podle příkazů z něj nastavuje vstupy H-můstků.")
d.para("Programy do obou mikrokontrolérů nahrajete z notebooku přes USB kabel ve vývojovém prostředí Arduino IDE. "
       "V Arduino IDE je můžete i upravovat a naměřené hodnoty sledovat v okně sériové konzole (Serial Monitor). Pro ESP32-S3 musí být v Arduino IDE "
       "nainstalovaná podpora desek „esp32“ od firmy Espressif a vybraná deska „ESP32S3 Dev Module“. Při zapojování "
       "a oživování postupujte postupně a zkuste rozchodit každý senzor zvlášť.")
d.para("Po získání údajů z microSD karty přes USB čtečku vložte naměřené údaje do tabulky (např. Excel) "
       "a zpracujte je do grafů.")

# ------------------------------------------------------------------ Závěr
d.h(1, "Závěr", new_page=True)
d.para("Vaším úkolem je rover zprovoznit, použít ho k průzkumu povrchu a výsledky zpracovat do protokolu:")
d.bullets([
    "Sestavte rover, zapojte elektroniku, nahrajte programy a ověřte, že ho ovládáte na dálku přes WiFi.",
    "Vyjeďte s roverem na povrch Marsu a během jízdy sbírejte data ze všech senzorů na microSD kartu. "
    "Poznamenejte si, kde a kdy jste měřili.",
    "Data přeneste do notebooku a vyhodnoťte je v Excelu: vytvořte grafy průběhu teploty, vlhkosti, tlaku "
    "a intenzity světla.",
    "Výsledky krátce okomentujte: jsou naměřené hodnoty reálné, odpovídají tabulkovým hodnotám a měřením "
    "na stanici? Čím mohou být ovlivněné?",
], numbered=True)
d.para("Odevzdáváte **protokol ve formátu PDF nebo Word**, stejně jako u ostatních experimentů. Grafy do něj vložte "
       "jako obrázky (snímky obrazovky z Excelu) a doplňte je komentářem. **Celý soubor Excel neodevzdávejte.**")

d.save(out)
