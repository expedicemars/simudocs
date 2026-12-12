import json
import sys

from builder import Doc
from common import IMG, bts_popis, obecne_zasady, pd_modul

template, out, pagemap = sys.argv[1], sys.argv[2], sys.argv[3]
pm = json.load(open(pagemap)) if pagemap != "-" else {}

from docx.enum.text import WD_ALIGN_PARAGRAPH
d = Doc(template, "Rover")
d.toc(pm)


def nxt(k=1):
    """Číslo k-tého následujícího obrázku (pro odkazy „obr. N“ v textu)."""
    return d.fig_no + k


# ------------------------------------------------------------------ Úvod
d.h(1, "Úvod")
d.para("Vaším cílem je sestavit kolový rover (robotické vozidlo na kolech), který vypustíte na povrch Marsu. "
       "Rover budete řídit ze skafandru, při testování v lodi testovacím ovladačem na notebooku. Zároveň budete "
       "pomocí několika senzorů měřit teplotu, vlhkost, atmosférický tlak, přítomnost silného magnetického pole "
       "a relativní intenzitu osvětlení. Naměřené údaje se ukládají na paměťovou kartu, následně je převedete do grafů "
       "a vyhodnotíte, jaké podmínky na povrchu panují. Výsledky porovnáte s údaji naměřenými v kosmické lodi "
       "a vyhodnotíte rozdíl mezi údaji z paluby a z povrchu.")
d.para("Experiment se skládá ze tří částí: mechanické konstrukce (kapitola 1), elektroniky (kapitola 2) a programu "
       "(kapitola 3). Programy pro oba mikrokontroléry napíšete sami. Dokumentaci (datasheety) a testovací ovladač "
       "vám připravilo pozemní velitelství EMMC (Expedition Mars Mission Control) ve sdílené složce – viz kapitola 3.")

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
       "z výstupu USB-C 2 powerbanky kabelem USB-C – USB-B (viz podkapitola Napájení).")
d.figure(IMG["rover_senzory"], "Schéma zapojení senzorů a modulu microSD karty k Arduinu Uno. "
         "Každá čára ve schématu znamená jeden vodič.", 16)
d.para("Následující podkapitoly popisují jednotlivé části podrobněji. Při zapojování se vždy držte obr. 2 a 3. "
       "Oba obvody jsou jinak samostatné – sdílejí jen powerbanku, každý mikrokontrolér má vlastní napájecí kabel.")

obecne_zasady(d, level=2)

d.h(2, "Napájení")
d.para("Celý rover napájí **jedna powerbanka**:")
d.bullets([
    "**Motory** – z výstupu USB-C 1 kabelem USB-C – USB-C do **modulu USB-C PD nastaveného na 12 V**, ze svorkovnice "
    "modulu vedou vodiče na svorky B+ a B− obou H-můstků.",
    "**Arduino Uno** – napřímo z výstupu USB-C 2 kabelem **USB-C – USB-B**.",
    "**ESP32-S3** – z výstupu USB-A kabelem USB-A – USB-C.",
])
d.para("Pokud Arduino přes kabel USB-C – USB-B nefunguje (nesvítí na něm zelená dioda ON), napájejte ho přes "
       "**druhý modul USB-C PD nastavený na 5 V**: kladný pól svorkovnice modulu připojte na pin **5V** Arduina "
       "a záporný na pin **GND**.")
pd_modul(d, level=3)

d.h(2, "Řídicí jednotky")
d.para("Mozkem roveru jsou dva mikrokontroléry: **ESP32-S3** a **Arduino Uno**. ESP32-S3 přijímá bezdrátově příkazy "
       "k jízdě a podle nich ovládá motory přes H-můstky. Rover lze **řídit ze skafandru** během výstupu na povrch, "
       "při testování v lodi **testovacím ovladačem** na notebooku (viz kapitola Ovládání). Arduino Uno zpracovává signály ze senzorů "
       "a ukládá naměřené údaje na microSD kartu. Oba mikrokontroléry jsou napájené z powerbanky (ESP32-S3 z výstupu "
       "USB-A, Arduino Uno z výstupu USB-C 2 kabelem USB-C – USB-B). Každý mikrokontrolér má "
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
d.para("Rover se ovládá přes **MQTT** – jednoduchý protokol, ve kterém si zařízení posílají krátké textové zprávy "
       "přes společný server (broker). Každá zpráva má **téma** (topic) a **obsah** (payload). ESP32-S3 se připojí "
       "k WiFi síti stanice a k MQTT serveru, přihlásí se k odběru příkazů a podle nich nastavuje H-můstky.")
d.para("Příkazy posílají **ovladače**: dva ve skafandrech (řízení během výstupu na povrch) a testovací ovladač na "
       "notebooku v lodi. **Řídit může vždy jen jeden ovladač** – ostatní jsou v pohotovosti. Přepínání mezi ovladači "
       "si řeší ovladače samy, rover ho nijak neřeší a provede každý příkaz, který přijde.")
d.para(f"Údaje pro připojení jsou v tab. {getattr(d, 'tab_no', 0) + 1}.")
d.table(["Položka", "Hodnota"], [
    ["WiFi síť (SSID)", "MarsBase"],
    ["Heslo WiFi", "Mars-wifi-2026"],
    ["Adresa MQTT serveru", "10.20.0.11"],
    ["Port MQTT serveru", "1883"],
    ["Jméno (MQTT)", "rover"],
    ["Heslo (MQTT)", "Mars-2026"],
], widths=[5, 6], left=True)
d.table_caption("Údaje pro připojení roveru k WiFi a k MQTT serveru.")
d.para(f"Rover používá tři témata (tab. {d.tab_no + 1}):")
d.table(["Téma", "Kdo posílá", "Obsah", "Jak"], [
    ["rover/cmd", "ovladač → rover", f"příkaz (viz tab. {d.tab_no + 2})", "rover odebírá (subscribe)"],
    ["rover/online", "rover", "online / offline", "retained; offline jako poslední vůle"],
    ["rover/state", "rover", "co rover právě dělá – stejná slova jako příkazy", "retained, po každé změně"],
], widths=[2.8, 3, 5, 5], left=True)
d.table_caption("MQTT témata roveru.")
d.table(["Příkaz", "Význam", "Motory"], [
    ["FORWARD", "jeď rovně", "obě strany dopředu"],
    ["BACKWARD", "couvej", "obě strany dozadu"],
    ["LEFT", "zatoč doleva", "levá strana dozadu, pravá dopředu"],
    ["RIGHT", "zatoč doprava", "levá strana dopředu, pravá dozadu"],
    ["STOP", "zastav", "všechny motory stojí"],
], widths=[3, 3.5, 7], left=True)
d.table_caption("Příkazy v tématu rover/cmd. Obsah zprávy je jen samotné slovo velkými písmeny, nic dalšího.")
d.para("Program pro ESP32-S3 napíšete sami. Musí splňovat tato pravidla:")
d.bullets([
    "Připojte se k WiFi a k MQTT serveru se jménem a heslem z tab. " + str(d.tab_no - 2) + ". Při připojení nastavte **poslední vůli** "
    "(last will): téma rover/online, obsah offline, retained. Server ji odešle sám, když se rover nečekaně odpojí. "
    "Knihovna PubSubClient to umí přímo ve funkci connect(): "
    "client.connect(\"rover\", jmeno, heslo, \"rover/online\", 0, true, \"offline\") – parametry jsou id klienta, "
    "jméno, heslo, téma poslední vůle, QoS, retained a obsah zprávy.",
    "Pro WiFi na ESP32-S3 použijte #include <WiFi.h>. Příklady z internetu často obsahují #include <ESP8266WiFi.h>, "
    "který je pro jiný čip a na ESP32-S3 se nepřeloží.",
    "Hned po připojení pošlete do tématu **rover/online** zprávu online (retained) a přihlaste se k odběru tématu "
    "**rover/cmd**.",
    "Po každé změně pohybu pošlete do tématu **rover/state** (retained) slovo podle toho, co rover právě dělá "
    "(FORWARD, BACKWARD, LEFT, RIGHT, STOP). Ovladače ho zobrazují.",
    "Ovladač posílá příkaz opakovaně (asi 5× za sekundu), dokud je tlačítko držené, a po puštění pošle STOP. "
    "**Když roveru 1 s nepřijde žádný příkaz, musí sám zastavit** – jinak by při výpadku spojení jel dál.",
    "Když se spojení s WiFi nebo se serverem přeruší, zastavte motory a připojte se znovu.",
    "Neznámý obsah zprávy ignorujte.",
])
d.h(3, "Testovací ovladač")
d.para("Ve sdílené složce od EMMC (viz kapitola 3) je program **OvladacRoveru.exe**. Spusťte ho na notebooku v lodi. Po spuštění se připojí k MQTT "
       "serveru a v prohlížeči otevře ovládací okno (obr. " + str(nxt()) + "). Okno programu nechte otevřené – jeho "
       "zavřením ovladač ukončíte. Nejdřív stiskněte **Převzít velení**; tím se ostatní ovladače přepnou do pohotovosti. "
       "Rover pak řiďte tlačítky nebo klávesami (šipky nebo W, A, S, D, mezerník = STOP). Rover jede, jen dokud "
       "tlačítko držíte.")
d.figure(IMG["ovladac"], "Testovací ovladač roveru. Vpravo je vidět, jestli je rover online, co právě dělá "
         "a který ovladač řídí.", 15)
d.para("Ovladač ukazuje také stav roveru z témat rover/online a rover/state, takže se hodí i ke kontrole vašeho "
       "programu: když rover ve stavu nepíše online nebo neukazuje, co dělá, chyba je v programu ESP32-S3.")

d.h(2, "Senzory")
d.para("K získání informací o okolním světě potřebujete senzory. Ty převádějí fyzikální veličiny na elektrické, "
       "které lze následně snadno zpracovat. Údaje ze senzorů zpracovává Arduino Uno. Senzory zapojte "
       "podle schématu (obr. 3) – stejné piny pak použijete ve svém programu (souhrn je v kapitole 3).")
d.para("K dispozici máte fotorezistor PGM5549, Hallův senzor TLE4905L, modul BMP280 měřící atmosférický tlak "
       "a teplotu (připojuje se přes převodník logických úrovní) a senzor AM2302 měřící teplotu a vlhkost. Podrobnější popis jednotlivých senzorů je v následujících "
       "podkapitolách. Datasheety najdete ve sdílené složce od EMMC (viz kapitola 3).")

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
       "s mikrokontrolérem přes sběrnici I²C. Pro práci s ním použijte knihovnu **Adafruit BMP280**. "
       "Výstupem je hodnota statického atmosférického tlaku v hektopascalech (hPa) a teplota. Knihovna umí z tlaku "
       "spočítat i nadmořskou výšku – jako tlak na hladině moře zadejte 1013,25 hPa.")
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
       "po jednom datovém vodiči. Pro zpracování použijte knihovnu **DHT sensor library** (typ DHT22); výstupem "
       "je teplota ve stupních Celsia a relativní vlhkost v procentech.")
d.para("Napájecí vodiče senzoru připojte na 5 V a GND a datový vodič na digitální vstup **D3**. Mezi datový vodič "
       "a 5 V zapojte rezistor 10 kΩ (pull-up). Pořadí a barvy vodičů ověřte podle popisu na senzoru nebo v datasheetu.")
d.figure(IMG["am2302"], "Senzor teploty a vlhkosti AM2302 (DHT22).", 4)

d.h(3, "Modul microSD karty")
d.para("Naměřené údaje ze všech senzorů se ukládají na microSD kartu (naformátovanou na FAT32). K tomu slouží "
       "modul čtečky microSD karet. Pro správnou komunikaci se držte schématu zapojení senzorů. Pro zápis použijte "
       "knihovnu **SD** (je součástí Arduino IDE).")
d.para("Pin **VCC** připojte na 5 V a **GND** na zem. Pin **CS** připojte na digitální pin **D4**, **SCK** na **D13**, "
       "**MOSI** na **D11** a **MISO** na **D12**.")
d.figure(IMG["microsd"], "Modul čtečky microSD karet.", 4.5)

# ------------------------------------------------------------------ 3. Program
d.h(1, "3. Notebook a program", new_page=True)
d.para("Všechny podklady k roveru vám připravilo pozemní velitelství **EMMC** (Expedition Mars Mission Control). "
       "Najdete je na palubním notebooku ve sdílené složce s EMMC, v podsložce:")
d.para("**od EMMC\\data k roveru**", align_justify=False).alignment = WD_ALIGN_PARAGRAPH.CENTER
d.para("V ní jsou:")
d.bullets([
    "**datasheety** všech použitých součástek a modulů,",
    "**testovací ovladač OvladacRoveru.exe** (viz kapitola Ovládání).",
])
d.para("**Programy pro oba mikrokontroléry napíšete sami:** pro ESP32-S3 podle kapitoly Ovládání (připojí se přes WiFi "
       "k MQTT serveru a podle příkazů nastavuje vstupy H-můstků), pro Arduino Uno podle následující podkapitoly. "
       "Když budete něco potřebovat nebo narazíte na problém, ozvěte se EMMC.")
d.para("Programy nahrajete z notebooku přes USB kabel ve vývojovém prostředí **Arduino IDE**. Potřebné knihovny "
       "nainstalujete ve Správci knihoven (Library Manager). Pro ESP32-S3 musí být v Arduino IDE nainstalovaná podpora "
       "desek „esp32“ od firmy Espressif a vybraná deska „ESP32S3 Dev Module“. Naměřené hodnoty můžete sledovat v okně "
       "sériové konzole (Serial Monitor). Při oživování postupujte postupně a rozchoďte nejdřív každý senzor zvlášť.")
d.para("Tipy k nahrávání programů:")
d.bullets([
    "**ESP32-S3 má dva USB konektory** (označené USB a COM). Nahrávejte přes konektor **COM**. Když se v Arduino IDE "
    "neobjeví port nebo nahrávání skončí chybou, přepněte desku do režimu nahrávání: podržte tlačítko **BOOT**, "
    "krátce stiskněte **RST** a pusťte BOOT. Po nahrání stiskněte RST, aby se program spustil.",
    "**Překlad programu pro ESP32-S3 trvá dlouho** (i několik minut). Nepřerušujte ho, Arduino IDE nezamrzlo.",
    "V sériové konzoli nastavte stejnou rychlost, jakou máte v programu v Serial.begin(), doporučujeme **115200**. "
    "Jinak uvidíte jen nesmyslné znaky.",
    "Když se Arduino Uno nedá naprogramovat přes USB (port se neobjeví nebo nahrávání selže), řekněte si EMMC "
    "o programátor **USBasp** a nahrajte program přes něj (v Arduino IDE *Nástroje → Programátor → USBasp* "
    "a *Nahrát pomocí programátoru*).",
    "Napětí ověřujte **multimetrem** z robobedny, než cokoli připojíte k mikrokontrolérům (zejména 12 V z modulu USB-C PD).",
])

d.h(2, "Program pro Arduino Uno")
d.para("**Program pro Arduino Uno si také vytvoříte sami.** Program má v pravidelném intervalu (např. každé 2 s) "
       "přečíst všechny senzory, naměřené hodnoty připsat jako nový řádek do souboru na microSD kartě a zároveň je "
       "vypsat do sériové konzole. Piny a knihovny jsou shrnuté v tab. " + str(getattr(d, "tab_no", 0) + 1) + ".")
d.table(["Senzor", "Pin Arduina", "Jak číst"], [
    ["fotorezistor", "A3", "analogRead(), hodnota 0–1023"],
    ["Hallův senzor TLE4905L", "D2", "digitalRead(), log. 0 = magnet u senzoru"],
    ["AM2302 (DHT22)", "D3", "knihovna DHT sensor library, typ DHT22"],
    ["BMP280", "SDA (A4), SCL (A5)", "knihovna Adafruit BMP280, adresa 0x76"],
    ["microSD modul", "CS D4, SCK D13, MOSI D11, MISO D12", "knihovna SD"],
], widths=[4, 5, 6.5], left=True)
d.table_caption("Piny a knihovny pro program Arduina Uno (podle schématu na obr. 3).")
d.para("Po získání údajů z microSD karty přes USB čtečku vložte naměřené údaje do tabulky (např. Excel) "
       "a zpracujte je do grafů.")

# ------------------------------------------------------------------ Závěr
d.h(1, "Závěr", new_page=True)
d.para("Vaším úkolem je rover zprovoznit, použít ho k průzkumu povrchu a výsledky zpracovat do protokolu:")
d.bullets([
    "Sestavte rover, zapojte elektroniku, nahrajte programy a ověřte, že ho ovládáte testovacím ovladačem.",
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
