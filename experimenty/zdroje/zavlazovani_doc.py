import json
import sys

from builder import Doc
from common import IMG, bts_popis, obecne_zasady, pd_modul

template, out, pagemap = sys.argv[1], sys.argv[2], sys.argv[3]
pm = json.load(open(pagemap)) if pagemap != "-" else {}

d = Doc(template, None)
d.toc(pm)


def nxt():
    return d.fig_no + 1


# ------------------------------------------------------------------ Úvod
d.h(1, "Úvod")
d.para("Vaším cílem je sestavit automatické zavlažovací zařízení, které bude přesně a opakovaně zalévat květináče "
       "na palubě. Pro provedení experimentu je potřeba sestavit mechanickou konstrukci lineárního posunu se zalévacími "
       "tryskami a hydraulickým systémem, napojit krokový motor a čerpadla na řídicí elektroniku a naprogramovat "
       "řídicí jednotku Arduino Uno tak, aby definovaným způsobem řídila zalévání.")
d.para("Návod má dvě části. Kapitoly 1 a 2 vysvětlují teorii – jak funguje lineární posun, krokový motor, čerpadla "
       "a použité elektronické moduly. Kapitoly 3 a 4 popisují, co máte k dispozici a jak vše sestavit a zapojit. "
       "V příloze najdete popis práce s osciloskopem. Datasheety k modulům najdete na notebooku ve složce "
       "Zavlažování/Datasheets.")

# ------------------------------------------------------------------ 1. Mechanika (teorie)
d.h(1, "1. Mechanická konstrukce")
d.para("Mechanická konstrukce se skládá ze dvou základních částí – mechaniky a hydraulického systému.")
d.h(2, "Mechanika")
d.h(3, "Lineární posun")
d.para("Pro experiment potřebujete vytvořit zařízení schopné přesného lineárního posunu. Říká se mu lineární, "
       "protože zajišťuje pohyb po přímce. Kontrolovaný lineární pohyb se v praxi nejčastěji vytváří přeměnou "
       "kruhového, otáčivého pohybu (například elektromotoru). K převodu se využívá například série ozubených kol "
       "spolu s ozubenými hřebeny, kdy ozubené kolečko „šplhá“ po hřebeni, nebo kolo popojíždí v drážce. Dalším "
       "způsobem je využití šroubovice s maticí či jiným tělesem s vnitřním závitem: šroubovice se otáčí a matice je "
       "zafixovaná tak, aby se nemohla otáčet. Výsledkem je lineární posun matice ve směru šroubovice.")
d.para("Existují i lineární motory, tedy motory, které přímo vykonávají pohyb po přímce bez přeměny z pohybu "
       "otáčivého. Tělesy pohybují díky elektromagnetické síle: posuv je po celé délce vybavený elektromagnety, které "
       "se postupně spínají a vypínají tak, aby se pojezd pohyboval daným směrem, danou rychlostí a případně "
       "do definované pozice.")
d.para("Lineární motory dovedou být velmi přesné, ale jsou také velmi drahé a náročné na výrobu. Proto se v praxi "
       "nejčastěji využívají již zmíněné šroubovice. Najdete je například u fréz a 3D tiskáren.")
d.para("Na díl s vnitřním závitem pak stačí přišroubovat mechanickou konstrukci, která se bude pohybovat nad "
       "zavlažovanou plochou. Konstrukci vytvořte dostatečně robustní, aby ji pákové momenty neohýbaly a neovlivňovaly "
       "přesnost pohybu celého zavlažovacího systému.")

d.h(3, "Krokové motory – přesný posun")
d.para("Přesnost lineárního pohybu je určená přesností otáčení motoru. U běžných stejnosměrných nebo střídavých "
       "elektromotorů nelze dosáhnout vysoké přesnosti, protože je nelze rozjet a zastavit s požadovanou přesností "
       "(kvůli setrvačnosti, tření apod.). Proto se používají tzv. **krokové motory**. Krokový motor se skládá "
       "například ze dvou skupin cívek ve statoru a vícepólového magnetu na rotoru. Sepnutím jedné skupiny cívek "
       "vznikne magnetické pole a příslušné póly magnetu se přitáhnou k sepnutým cívkám; následným sepnutím druhé "
       "skupiny cívek se rotor pootočí k dalším pólům. Opakovaným spínáním obou skupin cívek dosáhneme otáčení rotoru "
       f"po přesně definovaných krocích, daných vzdáleností mezi sousedními póly rotoru, resp. cívkami statoru "
       f"(viz obr. {nxt()}).")
d.figure_multi([IMG["krok1"], IMG["krok2"]], "Ukázkové schéma vnitřního uspořádání krokového motoru.", 6.5)
d.para("Základní princip krokových motorů je tedy založený na přitahování rotoru k pevně daným bodům statoru pomocí "
       "elektromagnetické síly. Existují různé konstrukce krokových motorů, které se liší tím, zda vůbec používají "
       "magnet, kolik pólů magnet má a jak jsou zapojené skupiny cívek. Podle zapojení cívek se rozlišují dvě základní "
       "skupiny: **unipolární** a **bipolární**. Bipolární motory vyžadují změnu směru proudu v cívkách, u unipolárních "
       "teče cívkami proud vždy jen jedním směrem. Bipolární motory mají jednodušší konstrukci, ale vyžadují složitější "
       f"řídicí elektroniku; unipolární jsou na tom opačně (viz obr. {nxt()}).")
d.figure(IMG["unibi"], "Rozdíl v zapojení cívek a v řídicí elektronice mezi unipolárním a bipolárním motorem.", 12)
d.para("Roztočení krokového motoru vyžaduje střídavé spínání cívek, takže řízení krokového motoru je oproti běžnému "
       "elektromotoru výrazně složitější. Protože jsou krokové motory v průmyslu a výzkumu velmi rozšířené, vyvinulo "
       "se mnoho integrovaných obvodů a modulů, které jejich řízení obstarávají, včetně regulace rychlosti. Instrukce "
       "pak nezadáváte přímo motoru, ale integrovanému obvodu – **driveru**, který spínání jednotlivých skupin cívek "
       "provádí za vás. Příkladem takového driveru pro bipolární krokové motory je snadno dostupný a zároveň robustní "
       "**DRV8825**, který lze koupit připájený na plošném spoji i s nezbytnými rezistory a kondenzátory "
       f"(viz obr. {nxt()}).")
d.para("Většina driverů navíc nabízí víc funkcí než jen obyčejné krokování. Umožňují například **mikrokrokování**: "
       "driver reguluje proud do jednotlivých cívek a sepne obě skupiny cívek, ale každou jiným proudem. Výsledné "
       "magnetické pole pak drží rotor někde mezi póly. Drivery dále nabízejí omezení maximálního proudu, signalizaci "
       "přehřátí nebo poruchy apod.")
d.figure(IMG["drv_foto"], "Driver DRV8825 pro řízení krokových motorů osazený na desce plošného spoje "
         "včetně filtračních kondenzátorů, snímacích rezistorů apod.", 5)
d.para("Díky driverům se řízení krokových motorů redukuje na nastavení několika vstupů driveru do log. 1 nebo log. 0 "
       "a na generování napěťových pulzů, kdy každý příchozí pulz posune motor o jeden (mikro)krok. Konkrétní způsob "
       "řízení závisí na použitém driveru a je popsaný v jeho dokumentaci.")

d.h(3, "Synchronizace krokových motorů")
d.para("Výhodou krokových motorů je tedy přesný pohyb. Mají však jednu velkou nevýhodu – mohou **ztratit "
       "synchronizaci**. Oč jde? Představte si, že chcete, aby se motor otáčel velmi rychle. Sepnete jednu skupinu "
       "cívek a rotor se začne otáčet, ale kvůli setrvačnosti mu chvíli trvá, než se přitáhne na danou pozici. Pokud "
       "sepnete druhou skupinu cívek dřív, než se rotor stihl přitáhnout, začne ho druhá skupina táhnout zpět. Než se "
       "přitáhne, sepne se opět první skupina – a tak stále dokola. Rotor se zasekne v jedné pozici a jen se chvěje.")
d.para("Pokud motor příliš zatížíte, zvýší se setrvačnost a motor je potřeba řídit pomaleji. Když budete krokový motor "
       "nutit k příliš rychlým pohybům, může se stát, že driver vyšle proud pro 100 kroků, ale motor na 10 z nich "
       "nestihne zareagovat a otočí se jen o 90 kroků. Důležitý závěr: **pokud vyžadujete bezchybnou přesnost pohybu, "
       "řiďte krokové motory dostatečně pomalu.**")

d.h(2, "Hydraulický systém")
d.para("Hydraulický systém tvoří hadičky a aktivní prvek – čerpadlo. Existuje mnoho konstrukcí čerpadel se střídavými "
       "nebo stejnosměrnými elektromotory. Čerpadla mají omezenou výšku čerpání, která je daná jejich výkonem "
       "a konstrukcí, a nemusí být schopná udržet vyčerpanou kapalinu nad čerpadlem. Aby hydraulický systém správně "
       "fungoval, musí být navíc dobře utěsněný.")
d.para("V experimentu chcete dosáhnout přesného dávkování kapaliny na zavlažovanou plochu. Čerpadlu chvíli trvá, než "
       "načerpá kapalinu do rozvodných hadiček; tato doba závisí na tvaru a orientaci rozvodné soustavy v prostoru. "
       "Pokud navíc čerpadlem může ve vypnutém stavu protékat kapalina, bude velmi záležet na umístění nádrže a na výšce "
       "její hladiny. Podle principu spojených nádob se kapalina rozlije tak, aby výška hladiny v rozvodném systému "
       "byla stejná jako v nádrži – a to ovlivní dávkování. Optimálním řešením je zajistit v nádrži konstantní hladinu. "
       "Při nevhodném umístění nádrže nemusí čerpadla kapalinu do zavlažovacího systému vůbec dostat, nebo může voda "
       "z nádrže nekontrolovaně vytékat.")
d.para("Konstantní hladiny lze dosáhnout ventilem se zpětnou vazbou: plovák na tyči sepne tlačítko vždy, když je "
       "hladina dostatečně vysoko. Stisknutím tlačítka se vypne čerpadlo, které do hlavní nádrže dočerpává kapalinu. "
       "Když hladina poklesne (tlačítko se uvolní), čerpadlo se okamžitě zapne a hladinu doplní.")
d.para("Pro udržení konstantní hladiny lze využít i princip napáječky pro domácí zvířata. Ta se skládá z uzavřené "
       "zásobní nádoby, která je přes přepážku spojená s vnější miskou. Pokud hladina v misce klesne pod úroveň "
       "přepážky, proteče ze zásobní nádoby právě tolik vody, aby hladina opět dosáhla hrany přepážky.")
d.para("Obecně se vám při konstrukci rozvodného systému budou hodit znalosti hydrostatiky a hydrodynamiky.")

# ------------------------------------------------------------------ 2. Elektronika (teorie)
d.h(1, "2. Elektronika", new_page=True)
d.para("Tato kapitola popisuje použité elektronické moduly. Konkrétní zapojení celého zařízení najdete v kapitole 4.")
obecne_zasady(d, level=2)

d.h(2, "Napájení")
d.para("Celé zavlažovací zařízení se napájí z **jedné powerbanky** přes **modul USB-C PD nastavený na 12 V** "
       "(viz podkapitola Modul USB-C PD). Z 12 V se napájí krokový motor přes driver DRV8825, čerpadla přes H-můstky BTS7960B a přes pin "
       "VIN i řídicí jednotka Arduino Uno. Logika H-můstků se napájí z pinu 5V Arduina.")
d.para("Modul dodá nejvýše 3 A, což na krokový "
       "motor a čerpadla spuštěná přes PWM stačí. Pokud se powerbanka při přetížení vypne, odpojte ji a znovu připojte. "
       "Dávejte pozor na polaritu (+12 V na kladnou sběrnici, GND na zápornou) a na zkrat výstupu modulu. "
       "Šetřete powerbanku a nenechávejte zařízení zbytečně zapnuté.")
pd_modul(d, level=3, kam="na napájecí sběrnice nepájivého pole")

d.h(2, "Řídicí jednotka Arduino Uno")
d.para("Řídicí jednotkou zavlažovače je **Arduino Uno**. Generuje pulzy pro driver krokového motoru a signály PWM "
       "pro H-můstky čerpadel. Do Arduina nahrajete program z notebooku přes USB kabel (vývojové prostředí Arduino IDE). "
       "Při běhu zavlažovače je Arduino napájené přes pin **VIN** z modulu USB-C PD (12 V); při nahrávání programu může být "
       f"zároveň připojené USB. Rozložení pinů je na obr. {nxt()}. Piny označené vlnovkou (~) umí generovat PWM.")
d.figure(IMG["uno_pinout"], "Rozložení pinů Arduina Uno.", 13)

d.h(2, "H-můstek BTS7960B")
bts_popis(d)
d.para("V zavlažovači nepotřebujeme měnit směr čerpání – čerpadla čerpají jen jedním směrem. Využijeme proto "
       "každý polomůstek modulu samostatně: kladný vodič jednoho čerpadla připojíme na výstup **M+**, druhého čerpadla "
       "na **M−**, a záporné vodiče obou čerpadel přímo na **GND** (B−). Pin RPWM pak ovládá čerpadlo na M+, pin LPWM "
       "čerpadlo na M−. Dva moduly BTS7960B tak řídí **čtyři čerpadla nezávisle**.")
d.note("**Pozor:** čerpadla jsou stavěná na **5 V**, ale H-můstky je napájejí z 12 V. Čerpadla proto spouštějte "
       "**pouze přes PWM se střídou nejvýše asi 40 %**, tj. analogWrite(pin, 100). Hodnotu **255 (trvale zapnuto) "
       "nikdy nepoužívejte** – čerpadlo by dostalo plných 12 V a spálilo by se.")

d.h(2, "Driver DRV8825")
d.para(f"Driver DRV8825 slouží k řízení bipolárních krokových motorů. Následující odstavce popisují jeho funkce, vstupy "
       f"a výstupy (viz obr. {nxt()}).")
d.para("Driver obsahuje dva H-můstky, kterými přepíná polaritu proudu v cívkách krokového motoru, a integrovanou "
       "logiku, která hlídá proud pouštěný do cívek. Proud měří pomocí dvou snímacích rezistorů na plošném spoji. "
       "Maximální proud, který driver pustí do cívek motoru, lze nastavit potenciometrem, který je také na plošném spoji.")
d.para("Driver nabízí mikrokrokování 1/2, 1/4, 1/8, 1/16 a 1/32 kroku. Při mikrokrokování driver postupně zvyšuje "
       "a snižuje proud jednotlivými cívkami tak, aby se motor fyzicky posunul o jeden celý krok až po 2 až 32 pulzech. "
       "Uvnitř driveru je tabulka (posuvný registr) s pevně danými hodnotami poměrného proudu do cívek. Každý pulz "
       "na vstupu STEP posune ukazatel v tabulce o jednu pozici a výkonová část nastaví odpovídající proudy. Hodnoty "
       "v tabulce sledují funkci sinus, díky čemuž motor běží plynuleji. Mikrokrokování se volí piny M0, M1 a M2. "
       f"Na obr. {nxt() + 1} je ukázáno, jak se mění proud při 32 mikrokrocích.")
d.figure(IMG["drv_piny"], "Označení vstupů a výstupů driveru DRV8825.", 9)
d.figure(IMG["mikrokrok"], "Průběh proudu první a druhou cívkou krokového motoru při 32 mikrokrocích. Fázový posun "
         "mezi proudy určuje, kterým směrem se motor otáčí.", 13)

d.h(3, "Popis jednotlivých pinů")
d.bullets([
    f"**M0, M1, M2** – vstupy pro nastavení mikrokrokování podle tab. {getattr(d, 'tab_no', 0) + 1}. Log. 1 znamená napětí 2–5 V, "
    "log. 0 napětí 0–0,8 V. Poslední tři kombinace nastavují stejné mikrokrokování.",
])
d.table(["M2", "M1", "M0", "Režim"],
        [["0", "0", "0", "celý krok"],
         ["0", "0", "1", "1/2 kroku"],
         ["0", "1", "0", "1/4 kroku"],
         ["0", "1", "1", "1/8 kroku"],
         ["1", "0", "0", "1/16 kroku"],
         ["1", "0", "1", "1/32 kroku"],
         ["1", "1", "0", "1/32 kroku"],
         ["1", "1", "1", "1/32 kroku"]],
        widths=[1.6, 1.6, 1.6, 3.5])
d.table_caption("Nastavení mikrokrokování driveru DRV8825 piny M0–M2.")
d.bullets([
    "**DIR** – vstup pro nastavení směru otáčení. V log. 1 se motor točí jedním směrem, v log. 0 druhým. Konkrétní "
    "směr závisí i na připojení motoru.",
    "**STEP** – vstup, na kterém každá nástupná hrana (pulz) vyvolá jeden mikrokrok. Frekvence pulzů určuje rychlost "
    "otáčení. Pokud má motor držet pozici, stačí neposílat pulzy. Maximální frekvence je 250 kHz, větší motory však "
    "ztrácejí synchronizaci už okolo 10–20 kHz.",
    "**EN (ENABLE)** – povolení driveru. Vodorovná čárka nad názvem značí negaci: driver je aktivní v **log. 0**. "
    "V log. 1 driver nereaguje na STEP a výstupy A1, A2, B1, B2 jsou odpojené.",
    "**RST (RESET)** – log. 0 vrátí vnitřní tabulku mikrokroků na začátek (např. po 7 mikrokrocích začne driver znovu "
    "od prvního). V log. 1 není aktivní. Využívá se při velmi jemném mikrokrokování, kdy záleží i na pootočení "
    "o čtvrtinu kroku.",
    "**SLP (SLEEP)** – log. 0 uspí driver a sníží jeho spotřebu na minimum; obvod pak nereaguje, dokud není SLP "
    "v log. 1. Hodí se v zařízeních s nízkou spotřebou.",
    "**FLT (FAULT)** – výstup, kterým driver hlásí příliš velký proud do motoru (hrozí poškození tranzistorů) nebo "
    "přehřátí; aktivní je v **log. 0**. Při nadproudu se driver zastaví a čeká na restart pomocí log. 0 na pinu RST. "
    "Při přehřátí přestane pracovat, dokud nevychladne, a pak pokračuje v původním nastavení.",
    "**A1, A2, B1, B2** – výstupy do cívek krokového motoru. Konektor motoru má cívky zapojené správně, stačí ho "
    "připojit k této čtveřici pinů. Otočením konektoru změníte směr otáčení.",
    "**VMOT** – vstup napájení motoru, 8,2–45 V. Mezi VMOT a GND zapojte kondenzátor asi 100 µF.",
    "**GND** – musí být připojené ke společné zemi celého obvodu.",
])

# ------------------------------------------------------------------ 3. Sestavení
d.h(1, "3. Sestavení zařízení", new_page=True)
d.h(2, "Konstrukce lineárního posunu")
d.h(3, "Šroubovice")
d.para("Lineární posun, který máte k dispozici, je šroubovice dlouhá 80 cm s kolečkem s vnitřním závitem, na které "
       "můžete přišroubovat speciálně upravený díl stavebnice Merkur. Šroubovici uložíte do dvou ložisek. Dále máte "
       "k dispozici jednu dřevěnou desku dlouhou asi 90 cm. V desce jsou předvrtané díry pro podložky, na které lze přišroubovat ložiska. Do ložisek usadíte "
       "šroubovici tak, aby byla ve správné výšce vůči ose krokového motoru, který přišroubujete k držáku a s ním "
       "k dřevěné desce. Šroubovici s hřídelí krokového motoru spojíte spojkou (redukce 8,35 mm – 5 mm).")
d.para("Takto sestavená konstrukce nabízí posun o délce asi 75 cm. Na posun o celých 75 cm musí krokový motor "
       "vykonat 92 otáček. Z této informace si vypočtěte, kolik otáček je potřeba na posun o 1 cm, popř. jakou "
       "vzdálenost urazí posuv při určitém pootočení motoru.")
d.para("Šroubovice není úplně rovná, možná ji budete muset jemným ohýbáním narovnat. **Pozor – pokud šroubovici "
       "zlomíte, náhradní nemáte** a může to znamenat nesplnění experimentu. Nerovnosti šroubovice můžete korigovat "
       "mechanickým vedením, které zabrání vybočování konstrukce – jen pozor na nadměrné tření, které by mohlo způsobit "
       "ztrátu synchronizace krokového motoru. Nežádoucí důsledky křivosti lze částečně omezit i dostatečně těžkou "
       "konstrukcí, která se nebude tolik viklat.")

d.h(3, "Krokový motor a driver DRV8825")
d.para("Máte k dispozici jeden bipolární krokový motor na napětí 12 V s odporem jedné cívky 10 Ω. Jednou cívkou tedy "
       "může téct proud nejvýše 1,2 A. Jeden krok motoru znamená otočení hřídele o 1,8°, na jednu otáčku je tedy "
       "potřeba 200 kroků.")
d.para("Počet pulzů, které pošlete do driveru pro jednu otáčku, je potřeba vynásobit počtem mikrokroků. Chcete-li "
       "například, aby se motor otočil přesně o půl otáčky, musí fyzicky vykonat 100 kroků. Při nastavení 16 mikrokroků "
       "je tedy potřeba do driveru poslat 1 600 pulzů.")
d.para("Z toho spočítáte i rychlost a dobu chodu motoru: **otáčky za sekundu = frekvence pulzů / (200 × počet "
       "mikrokroků na krok)** a **doba chodu = počet pulzů / frekvence pulzů**. Například při 16 mikrokrocích "
       "a 1 600 pulzech za sekundu se motor otočí jednou za sekundu.")
d.para("K dispozici máte driver DRV8825 s chladičem na čipu. Neděste se – motorem tečou "
       "poměrně velké proudy okolo 1 A a jejich spínání hlavní čip zahřívá. Motor se podle zatížení může zahřát na "
       "30–60 °C, driver běžně na 40–70 °C.")
d.para("Potenciometr omezující proud do motoru je na driveru nastavený tak, aby nedošlo k přehřátí a motor měl "
       "zároveň dostatečný krouticí moment. Pokud potenciometrem nepootočíte, driver by měl dělat to, co od něj "
       "požadujete.")
d.para("Zvolte vhodně pomalou rychlost pohybu – tak, aby motor neztrácel synchronizaci a pohyboval se přesně, ale "
       "zároveň nebyl pro vaše potřeby příliš pomalý. Při testování motor pracoval přesně a rychle při frekvenci pulzů "
       "asi 5–20 kHz a 32 mikrokrocích na krok. Samozřejmě můžete použít i frekvenci mimo tento rozsah.")
d.para("Doporučujeme pracovat v režimu 32 mikrokroků na krok – pohyb motoru je pak nejplynulejší a dostatečně přesný. "
       "Pokud to bude z nějakého důvodu potřeba, můžete zvolit i jiné mikrokrokování. Vždy si ale ověřte, že se motor "
       "otáčí správně a neztrácí synchronizaci, což by po několika opakováních mohlo vést k výraznému posunutí "
       "celé konstrukce.")
d.para("Pulzy na vstupu STEP nemusí mít stejnou délku – rozhodující je okamžik příchodu nástupné hrany. Nejjednodušší "
       "je generovat z řídicí jednotky pomocí časovače signál se střídou 50 %, tedy signál, který je polovinu času "
       "v log. 1 a polovinu v log. 0.")
d.para("Pro ověření, že generujete signál správné frekvence, popř. pro měření stejnosměrného napětí, můžete použít "
       "osciloskop. Práce s ním je popsaná v příloze.")
d.para("Vřele doporučujeme naučit se nejdříve ovládat krokový motor samostatně, bez připojené šroubovice. Až řízení "
       "motoru zvládnete, připojte k němu šroubovici a zbytek konstrukce. Vyhnete se tak poškození konstrukce "
       "nečekaným pohybem motoru – motor má poměrně velkou sílu.")

d.h(2, "Konstrukce hydraulického systému")
d.para("Máte k dispozici **4 mini čerpadla**, která správně pracují jen tehdy, když jsou celá ponořená do čerpané "
       "kapaliny. Zajistěte, aby kontakty přívodu napětí do čerpadel nebyly ponořené v kapalině a nedocházelo k její "
       "nežádoucí elektrolýze. Motor čerpadla je stavěný na 5 V stejnosměrného napětí; v našem zapojení ho napájí "
       "H-můstek z 12 V pomocí PWM se střídou nejvýše 40 % (viz kapitola H-můstek BTS7960B).")
d.para("Mini čerpadla vyčerpají kapalinu nejvýše do výšky asi 35 cm. Když čerpadlo neběží, vyčerpaný sloupec vody "
       "se nad ním neudrží – čerpadlem voda volně protéká oběma směry už při malém tlaku.")
d.para("Dále máte k dispozici asi 9 metrů hadiček různých průměrů a další plastové díly, které můžete použít jako "
       "trysky. Při práci se vám může hodit tavná pistole, kterou utěsníte spoje, kde je to potřeba.")
d.para("K zapínání a vypínání čerpadel máte k dispozici **2 H-můstky BTS7960B**, které umožňují ovládat **4 čerpadla "
       "nezávisle**. Pokud chcete, aby se některá čerpadla chovala stejně, můžete jich připojit víc paralelně na jeden "
       "výstup – pak ale v programu nastavte nižší střídu, aby H-můstek ani powerbanka nebyly přetížené.")

d.h(1, "4. Celkové schéma zapojení", new_page=True)
d.para(f"Na obr. {nxt()} je celkové schéma zapojení zavlažovacího zařízení se čtyřmi nezávislými čerpadly. Zapojení "
       "pinů Arduina shrnuje tabulka pod schématem.")
d.figure(IMG["zavlazovani"], "Schéma zapojení veškeré elektroniky zavlažovacího zařízení se čtyřmi nezávislými "
         "čerpadly. Každá čára ve schématu znamená jeden vodič.", 16.5)
d.table(["Arduino", "Připojeno na", "Funkce"],
        [["D3", "BTS7960B č. 1 – RPWM", "čerpadlo Č1 (na M+)"],
         ["D5", "BTS7960B č. 1 – LPWM", "čerpadlo Č2 (na M−)"],
         ["D6", "BTS7960B č. 2 – RPWM", "čerpadlo Č3 (na M+)"],
         ["D11", "BTS7960B č. 2 – LPWM", "čerpadlo Č4 (na M−)"],
         ["D9", "DRV8825 – STEP", "pulzy pro krokový motor"],
         ["D8", "DRV8825 – DIR", "směr otáčení"],
         ["D7", "DRV8825 – EN", "povolení driveru (log. 0)"],
         ["D4 / D12 / D13", "DRV8825 – M0 / M1 / M2", "mikrokrokování"],
         ["5V", "VCC, R_EN, L_EN obou BTS7960B; RST a SLP driveru", "napájení logiky"],
         ["GND", "GND obou BTS7960B, GND modulu USB-C PD", "společná zem"],
         ["VIN", "+12 V z modulu USB-C PD", "napájení Arduina"]],
        widths=[3, 7, 5.5], font=9)
d.table_caption("Zapojení pinů Arduina Uno v zavlažovacím zařízení.")
d.para("Při zapojování dodržujte tyto body:").paragraph_format.keep_with_next = True
d.bullets([
    "Svorky **B+** obou H-můstků, pin **VMOT** driveru a pin **VIN** Arduina připojte na +12 V, svorky **B−**, GND driveru "
    "a GND Arduina na svorku GND modulu USB-C PD.",
    "Mezi +12 V a GND u driveru zapojte **kondenzátor asi 100 µF** (nebo jiný dostupný podobné kapacity). Dejte pozor "
    "na polaritu – záporný vývod je na straně, kde má kondenzátor světlý svislý pruh.",
    "Kladné vodiče čerpadel připojte na **M+** a **M−** H-můstků, záporné vodiče čerpadel na **GND (B−)**.",
    "Driver DRV8825 zasuňte do nepájivého pole a přes pole ho propojte s Arduinem a krokovým motorem. Piny RST a SLP "
    "propojte a připojte na 5 V.",
    "Zkontrolujte, že máte propojené země všech zařízení.",
    "Powerbanku připojte až nakonec, po kontrole celého zapojení a po ověření 12 V na výstupu modulu.",
])
d.note("**Pozor:** v programu nikdy nenastavujte na pinech čerpadel (D3, D5, D6, D11) hodnotu analogWrite větší "
       "než asi 100 ani digitalWrite(pin, HIGH) – čerpadla by dostala plných 12 V.")

# ------------------------------------------------------------------ Závěr
d.h(1, "Závěr", new_page=True)
d.para("Z tohoto experimentu **nepíšete klasický protokol**. Vaším úkolem je zavlažovací zařízení zprovoznit:")
d.bullets([
    "Sestavte lineární posun a hydraulický systém, zapojte elektroniku podle kapitoly 4 a napište program pro Arduino.",
    "Ověřte, že zařízení samo dojede ke každému květináči a zalije ho určeným množstvím vody – opakovaně a přesně.",
    "**Natočte video**, na kterém je vidět celý cyklus zalévání: pohyb posunu, spouštění jednotlivých čerpadel "
    "a návrat do výchozí polohy.",
], numbered=True)
d.para("Odevzdáváte **video funkčního zařízení**. Pokud něco nefunguje podle plánu, v krátkém komentáři k videu "
       "popište, co se nepovedlo a proč.")

# ------------------------------------------------------------------ Příloha
d.h(1, "Příloha: Práce s osciloskopem", new_page=True)
d.para("Osciloskop funguje jako voltmetr, který naměřené hodnoty napětí zobrazuje na displeji v závislosti na čase – "
       "a stejně jako s voltmetrem se s ním i měří. Nejčastěji budete měřit napětí vůči nulovému potenciálu (zemi GND, "
       "minus baterie). Černou zemnicí svorku v tom případě připojte na GND zařízení či minus baterie a červenou svorku "
       "na místo, kde chcete napětí měřit. Pokud zemnicí svorku připojíte špatně nebo ji nepřipojíte vůbec, může měřený "
       "signál „plavat“ podle toho, jaké napětí se na nezapojeném vodiči zrovna naindukuje (viz kapitola Nepřipojená "
       "svorka).")
d.para("Osciloskop ukládá do paměti několik set tisíc hodnot napětí za sekundu a musí je vhodně zobrazit. Pro stabilní "
       "obraz je potřeba nastavit rozsah amplitud, režim (auto, normal, single), časovou základnu a trigger. Následující "
       "informace se vám budou hodit při práci s jakýmkoliv osciloskopem – tyto funkce má každý. Lepší osciloskopy se "
       "liší větší vzorkovací rychlostí, větším počtem kanálů, více možnostmi triggerování atd.")
d.para(f"Na obr. {nxt()} jsou vyznačené všechny důležité části pro nastavení osciloskopu. Mezi funkcemi nastavovanými "
       "na displeji se přepíná tlačítkem „SEL“. Tlačítko „RESET“ osciloskop restartuje – hodí se, když se zasekne. "
       "Osciloskop nemá vypínač, vypíná se odpojením napájení. Napájí se napětím **9 V**.")
d.figure(IMG["osc"], "Popis jednotlivých částí osciloskopu důležitých pro nastavení funkce.", 13)
fig_osc = d.fig_no

d.h(2, "Nastavení amplitud a časové základny")
d.para("Nejprve nastavte rozsah amplitud signálu dvěma posuvníky v levé dolní části osciloskopu. Jedním volíte řád "
       "měřeného napětí (10 mV, 100 mV nebo 1 V), druhým násobení vstupního signálu (1×, 2× nebo 5×). Součin obou "
       "hodnot určuje napětí, které odpovídá výšce jednoho dílku mřížky – například při 100 mV a 2× odpovídá jeden "
       f"čtvereček 200 mV. Tato hodnota je zobrazená v levém dolním rohu displeje (viz obr. {fig_osc}). Pokud signál "
       "nevidíte, může ležet mimo zobrazovaný rozsah. Největší rozsah je 5 V na dílek a nad i pod osou jsou 4 dílky, "
       "největší zobrazitelný rozkmit signálu je tedy 40 V.")
d.para("Pokud nastavíte malý rozsah a změříte větší napětí, osciloskop tím nezničíte. Neměřte ale napětí větší, než je "
       "maximální zobrazitelný rozsah (zde 40 V) – osciloskop sice vydrží i víc, ale je potřeba znát jeho mez.")
d.para(f"Časovou základnu najdete uprostřed displeje jako číslo s časovou jednotkou (viz obr. {fig_osc}). Určuje "
       "měřítko vodorovné časové osy – např. 10 µs znamená, že jeden vodorovný dílek představuje deset mikrosekund.")

d.h(2, "Nastavení triggeru")
d.para("Trigger umožňuje vybrat v měřeném signálu určitou událost a zobrazit průběh vzhledem k ní. Nejzákladnější "
       "událostí je nástupná nebo sestupná hrana: osciloskop hlídá, zda napětí překročilo určitou hodnotu směrem nahoru "
       "(nástupná hrana) nebo dolů (sestupná hrana). Když událost nastane, vytvoří se v datech časová značka a osciloskop "
       "zobrazí data před ní a za ní. Laicky řečeno – trigger zachytí signál tak, aby byl na displeji stabilní.")
d.para("Zda triggerujete na nástupnou, nebo sestupnou hranu, ukazuje displej v pravém dolním rohu. Úroveň triggeru "
       "je zobrazená šipkou v pravé části displeje a její hodnota v pravém horním rohu (viz obr. "
       f"{fig_osc}). Úroveň posunete tlačítky „+“ a „−“; pro plynulý posun je podržte déle. Při plynulém posouvání "
       "úroveň občas přeskočí – jde o chybu ovládání osciloskopu. Zda je trigger aktivovaný, ukazuje zelená dioda "
       "v dolní části osciloskopu.")

d.h(2, "Nastavení režimu")
d.para("Osciloskop má tři základní režimy – auto, normal a single –, které se liší tím, jak zobrazují naměřená data.")
d.bullets([
    "**Auto** zobrazuje všechna aktuálně měřená data přímo na displeji a případně umí průběh zarovnávat podle triggeru.",
    "**Normal** zobrazí signál vždy, když nastane triggerovací událost. Pokud nenastane, zůstane na displeji poslední "
    "zachycený průběh. V tomto režimu je proto nutné správně nastavit trigger.",
    "**Single** slouží k zachycení jediné události. Jakmile přijde trigger, událost se zobrazí a zůstane na displeji, "
    "dokud nestisknete tlačítko „OK“. Osciloskop v tomto režimu zaznamená jen krátký úsek (nejvýše asi 20 ms), delší "
    "průběhy sledujte v režimu normal nebo auto. Výhodou je, že zachytí první triggerovací událost – můžete si tak "
    "prohlédnout například počáteční zákmity.",
])
d.para("Jednorázový snímek signálu lze pořídit i v režimu auto stisknutím tlačítka „OK“, které zmrazí právě "
       "zobrazený průběh.")
d.figure(IMG["osc_piezo"], "Záznam elektrického impulzu vzniklého klepnutím na piezokrystal zachycený v režimu single.", 10)

d.h(2, "Vazba signálu – měření střídavé složky napětí")
d.para(f"Vlevo od časové základny je značka DC, AC nebo GND, která označuje vazbu signálu (viz obr. {fig_osc}). "
       "Při volbě DC měří osciloskop vstupní signál beze změny. Při volbě AC odstraní ze signálu vazebním kondenzátorem "
       "stejnosměrnou složku – ukazuje tedy jen změny vstupního napětí. Volbu GND nepoužívejte: uzemní vstup "
       "a na displeji uvidíte stále nulové napětí. Nastavení vazby si před měřením vždy zkontrolujte, ať vás naměřené "
       "hodnoty nepřekvapí.")

d.h(2, "Posun signálu")
d.para(f"Nulovou úroveň signálu i okamžik triggeru (nulový čas) můžete posouvat – slouží k tomu dva posuvníky "
       f"(viz obr. {fig_osc}). Posun nuly posune signál nahoru nebo dolů, což se hodí, když se průběh překrývá "
       "se zobrazenými hodnotami frekvence, napětí apod. Posun v čase se hodí, když chcete sledovat děj, který "
       "nastal dlouho po triggeru nebo ještě před ním.")

d.h(2, "Měřené charakteristiky signálu")
d.para("Osciloskop kromě zobrazení signálu počítá i další charakteristiky – frekvenci, periodu, střídu (duty cycle), "
       "průměrné, maximální a minimální napětí apod. – a zobrazuje je na displeji. **Tyto hodnoty berte s rezervou.** "
       "Není známé, jakým algoritmem je osciloskop počítá, a pokud signál není čistě obdélníkový, trojúhelníkový "
       "nebo sinusový, nemusí být některé hodnoty (včetně frekvence) správné. Proto je raději vždy porovnejte "
       "s časovým a napěťovým měřítkem mřížky.")

d.h(2, "Nepřipojená svorka – signál 50 Hz")
d.para("Pokud černá svorka GND není připojená na konstantní potenciál, nebo se prstem dotknete červené svorky, "
       "měříte napětí na sobě. Neuzemněný vodič mění potenciál vlivem elektromagnetického rušení, nejsilnější je rušení "
       "o frekvenci 50 Hz z okolní elektrické sítě. Při špatně připojené svorce GND proto můžete na osciloskopu vidět "
       "signál 50 Hz, který se indukuje na vstupu. **Nejde o signál z vašeho obvodu** – máte špatně připojené svorky. "
       "Totéž nastane, když přiložíte prst na měřicí svorku: vaše tělo funguje jako anténa, na které se indukuje "
       f"střídavé napětí 50 Hz s amplitudou i několika voltů (viz obr. {nxt()}).")
d.figure(IMG["osc_50hz"], "Signál 50 Hz změřený při nesprávně připojené černé svorce.", 10)

d.save(out)
