"""Sekce společné pro oba návody (aby byly texty sjednocené)."""
import os

S = os.path.dirname(os.path.abspath(__file__))
SCH = os.path.join(S, "..", "schemata")
IMG = {
    "pd_foto": f"{S}/img/pd_modul.jpg",
    "pd_shora": f"{S}/img/pd_modul_shora.jpg",
    "pd_prep": f"{SCH}/pd_prepinace.png",
    "podvozek": f"{S}/img/rover_p04_1_83.jpeg",
    "breadboard": f"{S}/img/rover_p07_1_97.png",
    "uno_pinout": f"{S}/img/rover_p08_2_103.jpeg",
    "web": f"{S}/img/rover_p10_1_108.jpeg",
    "ldr": f"{S}/img/rover_p11_1_112.jpeg",
    "tle": f"{S}/img/rover_p11_2_113.jpeg",
    "am2302": f"{S}/img/rover_p12_2_120.jpeg",
    "microsd": f"{S}/img/rover_p13_1_123.jpeg",
    "rover_pohon": f"{SCH}/rover_pohon.png",
    "rover_senzory": f"{SCH}/rover_senzory.png",
    "zavlazovani": f"{SCH}/zavlazovani.png",
    "bts": f"{SCH}/bts7960_pinout.png",
    "esp32": f"{SCH}/esp32s3_pinout.png",
    "bmp280": f"{SCH}/bmp280_modul.png",
    # zavlažování – původní obrázky
    "krok1": f"{S}/img/image2.PNG",
    "krok2": f"{S}/img/image3.PNG",
    "unibi": f"{S}/img/image4.gif",
    "drv_foto": f"{S}/img/image5.jpeg",
    "hmustek": f"{S}/img/image6.png",
    "drv_piny": f"{S}/img/image8.jpeg",
    "mikrokrok": f"{S}/img/image9.PNG",
    "osc": f"{S}/img/image13.jpg",
    "osc_piezo": f"{S}/img/image14.jpeg",
    "osc_50hz": f"{S}/img/image15.jpeg",
}


def obecne_zasady(doc, level=2):
    """Značení vodičů, obecné zásady a nepájivé pole – stejné v obou návodech."""
    doc.h(level, "Značení vodičů a obecné zásady" if level == 2 else "Značení vodičů a obecné zásady")
    doc.para("Při zapojování elektroniky dodržujte následující zásady. Chrání vás před zkratem a před zničením modulů, "
             "které na palubě nemáte čím nahradit.")
    doc.bullets([
        "**Barvy vodičů:** pro zem (GND, 0 V) používejte černý vodič, pro napájení vodič teplé barvy, typicky červený. "
        "Pro signály si zvolte libovolné další barvy – ve schématech jsou barevně odlišené jen kvůli přehlednosti. "
        "Přehledné zapojení vám ušetří čas při hledání chyb.",
        "**Společná zem:** záporné vodiče napájení (GND) všech modulů v jednom obvodu musí být navzájem propojené. "
        "GND je vodič, vůči kterému měříme všechna napětí. Bez společné země logické obvody nefungují správně "
        "a v krajním případě se mohou poškodit.",
        "**Napájení až nakonec:** napájení připojte, až když máte vše zapojené a zkontrolované. Nepřepojujte vodiče "
        "pod napětím – náhodný dotyk kontaktů může modul zničit.",
        "**Žádné plovoucí vstupy:** všechny používané logické vstupy modulů musí být připojené na definovanou hodnotu "
        "log. 1 nebo log. 0, jinak se modul může chovat náhodně.",
        "**Pozor na kov:** zabraňte tomu, aby se plošný spoj dotýkal stranou spojů kovové části (ani nalakované – lak se "
        "může odřít). Plošné spoje upevňujte na distanční sloupky a hlídejte volné konce drátů.",
        "**Svorkovnice:** šroubky ve svorkovnicích dotahujte pořádně, ať elektronika nepřestane fungovat kvůli "
        "uvolněnému kontaktu – ale ne přehnaně, ať nestrhnete závit.",
    ])
    doc.para("Propojení dírek na nepájivém kontaktním poli je znázorněné na obrázku níže. Na obou okrajích jsou "
             "dírky propojené podélně (červená a modrá řada) – používají se pro přívod napájení, kladného (+) a záporného (−) "
             "vodiče. Střední část je rozdělená na dvě samostatné poloviny. V každé polovině jsou vodivě propojené dírky "
             "v jednom sloupci (ABCDE, resp. FGHIJ), jednotlivé sloupce (1 až 30) jsou od sebe navzájem oddělené. "
             "Propojení mějte na paměti – snadno tak zabráníte nechtěnému zkratu.")
    doc.figure(IMG["breadboard"], "Vodivé propojení dírek na nepájivém kontaktním poli.", 14)


def bts_popis(doc, level=2):
    """Popis modulu BTS7960B – stejný text v obou návodech."""
    doc.para("H-můstek je zapojení čtyř tranzistorů do tvaru písmene H, které dovoluje pouštět proud spotřebičem "
             "jedním nebo druhým směrem – motor se tak může točit oběma směry. Řídicí jednotka (mikrokontrolér) sama "
             "nedokáže dodat dostatečný proud, aby motor roztočila; H-můstek funguje jako výkonový spínač, který "
             "podle slabých logických signálů z mikrokontroléru spíná velký proud do motoru.")
    doc.para("V experimentu používáte modul **BTS7960B** (někdy označovaný IBT-2). Modul obsahuje dva výkonové "
             "polomůstky BTN7960, které dohromady tvoří **jeden** H-můstek s proudem až 43 A. Jeden modul tedy řídí "
             "jeden motor nebo jednu skupinu motorů zapojených paralelně (oproti dřívějšímu L298N, který měl "
             "v jednom pouzdře H-můstky dva). Na modulu je velký chladič – za provozu se může zahřát, nezakrývejte ho.")
    doc.para("**Silová část:** napětí pro motory se přivádí na svorky **B+** a **B−** a musí být v rozsahu **6–27 V** "
             "(při nižším napětí se můstek vypne ochranou proti podpětí). Motor se připojuje na svorky **M+** a **M−**.")
    doc.para("**Logická část** se napájí přes pin **VCC** (3,3–5 V) a **GND** a ovládá se piny:")
    doc.bullets([
        "**RPWM** – signál pro polomůstek na straně M+; log. 1 (nebo PWM) točí motorem jedním směrem,",
        "**LPWM** – signál pro polomůstek na straně M−; točí motorem druhým směrem,",
        "**R_EN, L_EN** – povolení pravého a levého polomůstku (log. 1 = zapnuto); v našem zapojení jsou trvale "
        "připojené na VCC,",
        "**R_IS, L_IS** – výstupy pro měření proudu; nepoužíváme, nechte je nezapojené.",
    ])
    doc.para("Pokud jsou RPWM i LPWM v log. 0, jsou oba vývody motoru spojené se zemí a motor stojí (brzdí). "
             "Rychlost se řídí **pulzně šířkovou modulací (PWM)**: pin se velmi rychle střídavě zapíná a vypíná a poměr "
             "doby zapnutí k celé periodě (střída) určuje průměrné napětí na motoru. V Arduinu se PWM nastavuje funkcí "
             "analogWrite(pin, hodnota), kde 0 znamená vypnuto a 255 trvale zapnuto.")
    doc.figure(IMG["bts"], "H-můstek BTS7960B – svorky a piny modulu.", 16)


def pd_modul(doc, level=2, kam="na svorky B+ a B− H-můstků"):
    """Modul USB-C PD – nastavení výstupního napětí přepínači."""
    doc.h(level, "Modul USB-C PD – nastavení napětí")
    doc.para("Powerbanka sama dává jen 5 V. Vyšší napětí poskytne pouze tehdy, když si ho spotřebič vyžádá protokolem "
             "**USB-C Power Delivery (PD)**. To za nás udělá malý **modul USB-C PD** (čip CH224K): připojí se "
             "kabelem USB-C – USB-C k powerbance, vyžádá si zvolené napětí a přivede ho na zelenou šroubovací "
             f"svorkovnici (VBUS = +, GND = −), odkud ho vedete {kam}. Modul dodá nejvýše 3 A.")
    doc.figure_multi([IMG["pd_foto"], IMG["pd_shora"]], "Modul USB-C PD s přepínačem napětí: vlevo celkový pohled, "
                     "vpravo pohled shora (zelená svorkovnice, červený přepínač 1–3, konektor USB-C). "
                     "Zdroj fotografií: dratek.cz.", 6)
    doc.para("Výstupní napětí se volí trojicí přepínačů na červeném bloku. **Pro naše zařízení nastavte 12 V: "
             "přepínače 1 a 2 do polohy ON, přepínač 3 do polohy OFF** (viz obrázek). Přepínače nastavujte vždy "
             "při odpojené powerbance.")
    doc.figure(IMG["pd_prep"], "Nastavení přepínačů modulu USB-C PD. Zvýrazněný je řádek pro 12 V, které používáme.", 12)
    doc.note("**Před prvním připojením zátěže vždy změřte napětí na svorkovnici multimetrem** (bez připojené zátěže). "
             "Musí být 12 V. Pokud naměříte jen 5 V, powerbanka nebo kabel nepodporují PD – použijte jiný kabel "
             "nebo powerbanku. Pokud naměříte jiné napětí (9, 15 nebo 20 V), zkontrolujte přepínače a nic nepřipojujte.")
