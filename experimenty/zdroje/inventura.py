"""Inventura robobedny v2: jeden hlavní list „Seznam“ se vším, ostatní listy jsou z něj vytažené vzorci.

Podlisty používají jen INDEX/SMALL (žádné dynamické pole), takže fungují v Excelu 2010+, Excelu online,
Google Sheets i LibreOffice.
"""
import sys

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

OUT = sys.argv[1]
GH = "https://github.com/expedicemars/simudocs/blob/main/"
DS = GH + "datasheets/"
U = "https://dratek.cz/"


def F(c):
    c = "FF" + c
    return PatternFill("solid", fgColor=c, bgColor=c)


def CF(c):
    # podmíněné formátování: Excel bere u plné výplně barvu z bgColor (openpyxl defaultně plní jen fgColor)
    c = "FF" + c
    return PatternFill(fill_type="solid", start_color=c, end_color=c, bgColor=c)


GREEN, RED, ORANGE, YELLOW, PURPLE, GREY = "C6EFCE", "FFC7CE", "FFE0B2", "FFF2CC", "D9D2E9", "EDEDED"
ROVER, ZAVL, BOTH = "D9EAD3", "CFE2F3", "E6DDF2"
STAVY = ["Máme", "Koupit", "Objednáno", "Zajistí Jirka", "Ověřit"]
STAV_COL = {"Máme": GREEN, "Koupit": RED, "Objednáno": PURPLE, "Zajistí Jirka": ORANGE, "Ověřit": YELLOW}
EXP_COL = {"Rover": ROVER, "Zavlažování": ZAVL, "Oba": BOTH}
HEAD = F("38485C")
thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
LINK = Font(color="0563C1", underline="single")
MAXR = 400      # hlavní list: vzorce pomocných sloupců až do tohoto řádku (místo na nové položky)
VIEWR = 150     # podlisty: počet řádků se vzorci

wb = Workbook()


def header(ws, row, cols, widths):
    for j, (c, w) in enumerate(zip(cols, widths), 1):
        cell = ws.cell(row, j, c)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEAD
        cell.alignment = Alignment(vertical="center", wrap_text=True)
        cell.border = BORDER
        ws.column_dimensions[L(j)].width = w
    ws.row_dimensions[row].height = 30


def title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = Font(bold=True, size=16, color="38485C")
    ws["A2"] = sub
    ws["A2"].font = Font(italic=True, color="666666")


# =====================================================================  data
def R(pol, model="", exp="", cast="", need=None, have=None, stav="", buy=None, cena=None, url="", um="", krab="",
      ch="", vz="", pozn="", ds="", zdroj=""):
    return dict(pol=pol, model=model, exp=exp, cast=cast, need=need, have=have, stav=stav, buy=buy, cena=cena,
                url=url, um=um, krab=krab, ch=ch, vz=vz, pozn=pozn, ds=(DS + ds) if ds else "", zdroj=zdroj)


RB, MIMO = "Robobedna", "Mimo simulaci"
KS = "Krabička se senzory"
items = [
    # ---------------- Rover
    R("Mikrokontrolér WiFi", "ESP32-S3 N16R8 DevKit", "Rover", "Řízení", 1, 0, "Koupit", 1, 279,
      U + "arduino-platforma/180247-esp32-s3-n16r8-vyvojovy-modul-s-wifi-a-ble-5.0-nespajeny-s-pinovou-listou-v-baleni.html",
      pozn="Nahrazuje ESP8266. Dodává se s nepřipájenými lištami – připájet!", ds="mikrokontrolery/ESP32-S3-WROOM-1_modul_Espressif.pdf",
      zdroj="Nákup"),
    R("Arduino Uno", "klon R3 CH340", "Oba", "Řízení", 2, 0, "Koupit", 2, 177,
      U + "arduino-platforma/1258-eses-klon-arduino-uno-r3-ch340.html", pozn="1× rover (senzory), 1× zavlažování.",
      ds="mikrokontrolery/Arduino_Uno_R3_datasheet.pdf", zdroj="Nákup"),
    R("H-můstek (rover)", "BTS7960B (IBT-2)", "Rover", "Pohon", 2, 2, "Máme", um=RB, krab="Druhá krabice",
      pozn="Každý můstek řídí jednu stranu roveru. Nahrazuje L298N.", ds="drivery-motoru/BTS7960_modul.pdf", zdroj="Nákup 2025"),
    R("DC motor s převodovkou", "25GA-370 12 V 130 RPM", "Rover", "Pohon", 4, 0, "Koupit", 4, 139,
      U + "arduino/123005-motor-jga25-370-12v-130rpm-s-prevodovkou.html", zdroj="Nákup"),
    R("DC motor s převodovkou – záloha", "25GA-370 400 RPM", "Rover", "Pohon", 0, 4, "Máme", um=RB, krab="Druhá krabice",
      pozn="Lze použít místo 130 RPM (rychlejší, slabší).", zdroj="Nákup 2025"),
    R("Kolo 65 mm", "", "Rover", "Pohon", 4, 0, "Koupit", 4, 78,
      U + "arduino-platforma/180221-stylove-kolo-65-mm-modry-disk-s-12-paprsky.html", pozn="Ověřit, že pasuje na náboj 4 mm.",
      zdroj="Nákup"),
    R("Náboj kola na hřídel 4 mm", "", "Rover", "Pohon", 4, 0, "Koupit", 4, 45,
      U + "arduino-platforma/180251-naboj-kola-bronzovy-se-sroubem-4mm.html", zdroj="Nákup"),
    R("L-držák motoru", "pro 25GA-370", "Rover", "Pohon", 4, 0, "Koupit", 4, 58,
      U + "arduino-platforma/180240-l-drzak-pro-25mm-dc-motor-s-prevodovkou-25ga-370-hlinikovy-tloustka-3-mm.html",
      pozn="Zkontrolovat, jestli cena není za pár.", zdroj="Nákup"),
    R("Powerbanka s USB-C PD 12 V (motory roveru)", "PD ≥ 20 W", "Rover", "Napájení", 1, 0, "Zajistí Jirka", zdroj="Jirka"),
    R("Powerbanka 5 V (elektronika roveru)", "2× USB výstup", "Rover", "Napájení", 1, 0, "Zajistí Jirka", zdroj="Jirka"),
    R("Powerbanka s USB-C PD 12 V (zavlažování)", "PD ≥ 20 W", "Zavlažování", "Napájení", 1, 0, "Zajistí Jirka",
      pozn="Jediný zdroj zavlažovače – žádný síťový adaptér.", zdroj="Jirka"),
    R("Modul USB-C PD (přepínač 5–20 V)", "CH224K, nastavit 12 V", "Oba", "Napájení", 2, 0, "Koupit", 2, 32,
      U + "arduino-platforma/232511-power-modul-usb-c-pd-s-nastavitelnym-napetim-a-prepinacem.html",
      pozn="1× rover, 1× zavlažování. 12 V = přepínače 1, 2 ON, 3 OFF – ověřit multimetrem.", zdroj="Nákup"),
    R("Kabel USB-C – USB-C s podporou PD", "", "Oba", "Napájení", 2, 0, "Ověřit", pozn="Powerbanka → modul PD.", zdroj="Jirka"),
    R("USB kabely k mikrokontrolérům", "USB-C (ESP32), USB-B (Uno)", "Oba", "Řízení", 3, 0, "Ověřit",
      pozn="Klon Uno se většinou dodává s kabelem."),
    R("Tlak a teplota", "BMP280 (GY-BMP280)", "Rover", "Senzory", 1, 2, "Máme", um=RB, krab="Rover pytlík", ch="z B2",
      vz="fialový obdélník menší než 1 cm", pozn="Napájet 3,3 V! Nahrazuje BMP180.", ds="senzory/prostredi/BMP280_Bosch.pdf",
      zdroj=KS),
    R("Převodník logických úrovní 3,3 V ↔ 5 V", "4 kanály, BSS138, obousměrný (I²C)", "Rover", "Senzory", 1, 0, "Koupit", 1, 14,
      U + "arduino-platforma/1481-iic-i2c-5v-na-3.3v-obousmerny-prevodnik-logicke-urovne.html",
      pozn="Pro BMP280 (I²C 3,3 V) k Arduinu Uno (5 V). Připájet lišty.", zdroj="Nákup"),
    R("Tlak, teplota, vlhkost", "BME280", "Rover", "Senzory", 0, 2, "Máme", um=RB, krab="Rover pytlík", ch="z B2",
      vz="fialový čtverec menší než 1 cm", pozn="Návod ho nepoužívá (záloha).", ds="senzory/prostredi/BME280_Bosch.pdf",
      zdroj=KS),
    R("Teplota a vlhkost", "AM2302 / DHT22", "Rover", "Senzory", 1, 1, "Máme", um=RB, krab="Rover pytlík", ch="z B2",
      vz="bílá krychle s dírkami a čtyřmi vodiči", ds="senzory/prostredi/DHT22_AM2302_Aosong.pdf", zdroj=KS),
    R("Hallův senzor", "TLE4905L", "Rover", "Senzory", 1, 1, "Máme", um=RB, krab="Rover pytlík", ch="z CF3",
      vz="červená deska, stojící „tranzistor“", zdroj=KS),
    R("Magnet na test Hallova senzoru", "", "Rover", "Senzory", 1, 0, "Ověřit"),
    R("Fotorezistor", "PGM5549 / GL5549", "Rover", "Senzory", 1, 0, "Koupit", 1, 269,
      U + "arduino/121122-sada-rezistoru-1-2w-1-1r2-1m-ohm-500-kusu-3.html",
      pozn="Dratek má jen sadu 70 ks (obsahuje GL5549). Samotný kus jinde vyjde levněji.",
      ds="senzory/svetlo-uv/GL55xx_fotorezistor_GL5549.pdf", zdroj="Nákup"),
    R("Čtečka microSD karet (modul SPI)", "", "Rover", "Senzory", 1, 0, "Koupit", 1, 24,
      U + "arduino/993-ctecka-microsd-karet.html", ds="prevodniky-a-moduly/SN74LVC125A_microSD_modul.pdf", zdroj="Nákup"),
    R("microSD karta", "≤ 32 GB, FAT32", "Rover", "Senzory", 1, 0, "Koupit", 1, None, pozn="Dratek nemá – koupit jinde.",
      zdroj="Nákup"),
    R("USB čtečka microSD do notebooku", "", "Rover", "Senzory", 1, 0, "Koupit", 1, 12,
      U + "arduino-platforma/1364-usb-2.0-micro-sd-ctecka-pametovych-karet.html", zdroj="Nákup"),
    R("Rezistor 10 kΩ", "", "Rover", "Senzory", 3, 3, "Máme", um=RB, krab="Krabička odporů",
      pozn="Pull-up pro AM2302 a TLE4905L, dělič fotorezistoru.", zdroj=RB),
    R("Fólie proti radiaci / kryt roveru", "", "Rover", "Mechanika", 1, 0, "Ověřit", pozn="Kryt lze vytisknout na 3D tiskárně."),
    R("Nepájivé pole", "", "Oba", "Zapojení", 2, 2, "Ověřit", um=RB, krab="Rover pytlík / volně",
      pozn="Jedno pro rover, jedno pro zavlažování.", zdroj=RB),
    R("Dupont kabely M-F", "40 ks, 10 cm", "Oba", "Zapojení", 1, 0, "Koupit", 1, 32,
      U + "arduino-platforma/1560-10cm-dupont-m-f-kabely-barevne-40-zil-samec-samice.html", zdroj="Nákup"),
    R("Dupont kabely M-M", "40 ks, 10 cm", "Oba", "Zapojení", 1, 0, "Koupit", 1, 34,
      U + "arduino/1562-10cm-dupont-m-m-kabely-barevne-40-zil-samec-samec.html", zdroj="Nákup"),
    R("Merkur díly, šrouby, matky", "", "Oba", "Mechanika", 1, 1, "Máme", um=RB, krab="Merkur",
      vz="průhledná krychlová krabička, uvnitř velké zelené kolo", zdroj=RB),
    # ---------------- Zavlažování
    R("H-můstek (čerpadla)", "BTS7960B (IBT-2)", "Zavlažování", "Čerpadla", 2, 0, "Koupit", 2, 197,
      U + "arduino-platforma/1647-bts7960b-h-mustek-dc-43a.html",
      pozn="Každý polomůstek řídí jedno čerpadlo → 4 nezávislá. Nahrazuje L298N.", ds="drivery-motoru/BTS7960_modul.pdf",
      zdroj="Nákup"),
    R("Mini čerpadlo", "3–6 V ponorné", "Zavlažování", "Čerpadla", 4, 3, "Koupit", 1, 33,
      U + "arduino-platforma/1271-eses-mini-cerpadlo.html", um=RB, krab="Hydro",
      pozn="Máme 3, koupit 1. Z 12 V jen přes PWM ≤ 40 %!", zdroj=RB),
    R("Trubičky / hadičky", "cca 9 m", "Zavlažování", "Čerpadla", 1, 1, "Máme", um=RB, krab="Hydro", zdroj=RB),
    R("Driver krokového motoru", "DRV8825", "Zavlažování", "Posun", 1, 0, "Koupit", 2, 93,
      U + "arduino/1025-ramps1.4-drv8825-driver-pro-krokove-motory.html", pozn="Kupujeme 2 (druhý jako rezerva u nás).",
      ds="drivery-motoru/DRV8825_TI.pdf", zdroj="Nákup"),
    R("Krokový motor", "bipolární 12 V, 1,8°", "Zavlažování", "Posun", 1, 1, "Máme", um=RB, krab="Hydro", zdroj=RB),
    R("Šroubovice 80 cm s maticí", "", "Zavlažování", "Posun", 1, 1, "Máme", um=RB, krab="Spodek robobedny", zdroj=RB),
    R("Ložiska 2×, spojka 8,35/5 mm", "", "Zavlažování", "Posun", 1, 0, "Ověřit", pozn="Návod s nimi počítá."),
    R("Dřevěná deska ~90 cm (jeden kus)", "", "Zavlažování", "Posun", 1, 0, "Ověřit"),
    R("Kondenzátor 100 µF", "elektrolyt ≥ 25 V", "Zavlažování", "Napájení", 1, 1, "Máme", um=RB, krab="Krabička kapacitorů",
      vz="malá průhledná krabička 5×5×5 cm, žluté víko", zdroj=RB),
    R("Podložka pod zalévač", "", "Zavlažování", "Ostatní", 1, 1, "Máme", um=RB, krab="Vedle robobedny", zdroj=RB),
    R("Osciloskop", "DSO138", "Zavlažování", "Ostatní", 1, 1, "Máme", um=RB, krab="Osciloskop",
      vz="červené PCB s displejem v průhledném pouzdře", zdroj=RB),
    R("Napájení osciloskopu 9 V", "", "Zavlažování", "Ostatní", 1, 0, "Ověřit",
      pozn="Síťový adaptér nebude – vyřešit (baterie 9 V / PD modul na 9 V?)."),
    R("Tavná pistole", "", "Zavlažování", "Ostatní", 1, 0, "Ověřit", pozn="Na utěsnění hydrauliky."),
    # ---------------- Robobedna – ostatní
    R("Věci na rover z dřívějška + pásy", um=RB, krab="Kartonová krabice 3DJake", zdroj=RB),
    R("Žluté TT motory", "", have=4, um=RB, krab="Rover pytlík", pozn="Nahrazeny 25GA-370, rezerva.", zdroj=RB),
    R("Velký breadboard", um=RB, krab="Volně", vz="na červené kovové podložce", zdroj=RB),
    R("Krabička LEDek", um=RB, krab="Krabička LED", vz="bílý válec, průměr 10 cm, nápis LED", zdroj=RB),
    R("Šrouby a matky", um=RB, krab="Krabička PEREL", vz="průhledná krabička s přihrádkami", zdroj=RB),
    R("Velká krabice Merkuru", um=RB, krab="Velká krabice Merkuru", vz="průhledná krabice s bílým víkem", zdroj=RB),
    R("Volné dráty na stříhání / pájení", um=RB, krab="Krabice GM Electronics", zdroj=RB),
    R("Volné dráty", um=RB, krab="Stříbrná piksla + 2 pytlíky", zdroj=RB),
    R("Spare pytlíky", um=RB, krab="Volně", vz="průhledný pytlík vedle Merkuru", zdroj=RB),
    R("Baterky AA", "GP", um=RB, krab="Volně", zdroj=RB),
    R("LED pásek 12 V (spare)", um=RB, krab="Volně", vz="cívka LED pásků", zdroj=RB),
    R("Zrcátka na odražení laseru (SAMEL)", um=RB, krab="Krabička LAB Snacks", zdroj=RB),
    R("Lasery (SAMEL)", um=RB, krab="Černá krabička na nářadí", zdroj=RB),
]
# ---------------- Krabička se senzory (zbytek – mimo simulaci, kromě zmíněných výše)
sb = [
    ("IMU (drahé)", "BNO085", 1, "D2", RB, "černý obdélník, logo Adafruit", "nejlepší IMU co máme; návod ho nepoužívá", "senzory/imu/BNO085_CEVA.pdf"),
    ("Analogový teplotní senzor", "LM35", 1, "CF3", RB, "červená deska, ležící „tranzistor“", "návod ho nepoužívá", "senzory/prostredi/LM35_TI.pdf"),
    ("Mikrofon", "MCE101", 1, "CF3", RB, "větší váleček cca 7 mm", "návod ho nepoužívá", ""),
    ("UV senzor", "VEML6075", 1, "B2", MIMO, "červený čtverec 2×2 cm, logo SparkFun", "", "senzory/svetlo-uv/VEML6075_Vishay.pdf"),
    ("Driver motorů", "2PH64011A", 2, "A1", MIMO, "zelený čtverec 2×2 cm se 4 LED", "", ""),
    ("Driver krokových motorů", "2PH64011A", 1, "A2", MIMO, "zelený čtverec 2×2 cm se 4 LED", "ne ten na zavlažování", ""),
    ("Segmentové displeje", "?", 3, "A3", MIMO, "jeden čtyřmístný, dva jednomístné", "", ""),
    ("OLED displej", "nfp13155-61AY", 1, "A4", MIMO, "malý displej", "předpoklad řadiče SSD1306", "displeje/SSD1306_OLED_radic.pdf"),
    ("Kontrolér motoru", "L293DNE", 1, "A5", MIMO, "černý obdélníkový čip", "", "drivery-motoru/L293D_TI.pdf"),
    ("USB převodník („bootloader“)", "HW-597", 1, "A6", MIMO, "černé PCB s USB", "ověřit čip", "mikrokontrolery/CH340_USB-serial_WCH.pdf"),
    ("?", "YF08E13K", 1, "B1", MIMO, "", "neidentifikováno", ""),
    ("IMU", "MPU9250", 1, "B1", MIMO, "", "", "senzory/imu/MPU9250_InvenSense.pdf"),
    ("ADC převodník na I²C", "ADS1115", 1, "B1", MIMO, "", "", "prevodniky-a-moduly/ADS1115_TI.pdf"),
    ("Teplota a vlhkost", "DHT11", 1, "B3", MIMO, "", "", "senzory/prostredi/DHT11_Aosong.pdf"),
    ("Spínač", "relé", 1, "B4", MIMO, "modrá krabička na PCB", "", "prevodniky-a-moduly/SRD-05VDC-SL-C_rele_Songle.pdf"),
    ("Piezo", "piezo", 2, "C1", MIMO, "piezo reproduktor na černé destičce, 3 vodiče", "", ""),
    ("Tlačítko", "button", 1, "C1", MIMO, "tlačítko na černé desce", "", ""),
    ("Měřič náklonu", "rtuťový náklonoměr", 2, "C1", MIMO, "skleněná věc s kuličkou", "", ""),
    ("Laser", "laser", 1, "C1", MIMO, "malé černé „pero“ na desce", "", ""),
    ("Měřič vzdálenosti (IR)", "IR-08H", 1, "C2", MIMO, "černý obdélník, 4 piny, 2 potenciometry", "", "senzory/vzdalenost/LM393_komparator_IR-08H.pdf"),
    ("Menší měřič vzdálenosti (IR?)", "?", 1, "C2", MIMO, "jako IR-08H, menší, jeden potenciometr", "", "senzory/vzdalenost/LM393_komparator_IR-08H.pdf"),
    ("Čtečka SD karet (velkých)", "?", 1, "CD5", MIMO, "", "", ""),
    ("Mini zdroj pro breadboard", "YwRobot Power MB V2", 1, "CD5", MIMO, "", "", "napajeni/AMS1117_stabilizator.pdf"),
    ("Ethernet konektor", "HR911105A", 1, "CD6", MIMO, "", "pokud je na desce ENC28J60", "prevodniky-a-moduly/ENC28J60_Ethernet_HR911105A.pdf"),
    ("IMU", "MPU6050", 4, "D1", MIMO, "", "", "senzory/imu/MPU6050_InvenSense.pdf"),
    ("IMU", "MPU9250", 1, "D1", MIMO, "", "", "senzory/imu/MPU9250_InvenSense.pdf"),
    ("Tlak, teplota, vlhkost", "BME280 (C2C3R2P1)", 1, "E1", MIMO, "obdélník se stříbrným senzorem", "", "senzory/prostredi/BME280_Bosch.pdf"),
    ("?", "?", 2, "E1", MIMO, "modrý obdélník", "neidentifikováno", ""),
    ("Step-down stabilizátor", "AMS1117", 1, "E1", MIMO, "", "", "napajeni/AMS1117_stabilizator.pdf"),
    ("Drobnosti", "", None, "E2, F1", MIMO, "", "", ""),
    ("StepStick", "A4988?", 4, "F2", MIMO, "červené obdélníčky s lištami na obou stranách", "", "drivery-motoru/A4988_Allegro_StepStick.pdf"),
    ("Mikrofon?", "?", 1, "CF3", MIMO, "červený obdélníček s černým kolečkem", "", ""),
    ("?", "?", 1, "CF3", MIMO, "červená deska, jako černý keramický kondenzátor", "", ""),
    ("IR dioda", "IR dioda", 1, "CF3", MIMO, "červená deska", "", ""),
    ("Detektor záření?", "?", 1, "CF3", MIMO, "červená deska, zelená ampule", "", ""),
    ("Vlhkost půdy", "HW-390", 3, "CF4", MIMO, "černá lopatka", "", "senzory/plyn-puda/TLC555_TI_pro_HW-390.pdf"),
    ("Detekce úniku plynu", "FC-22 (MQ-2)", 5, "EF5", MIMO, "PCB s velkým stříbrným cedníkem", "", "senzory/plyn-puda/MQ-2_plynovy_senzor_FC-22.pdf"),
    ("?", "?", None, "EF6", MIMO, "", "", ""),
]
for co, model, ks, ch, um, vz, pozn, ds in sb:
    items.append(R(co, model, have=ks, um=um, krab=KS, ch=ch, vz=vz, pozn=pozn, ds=ds, zdroj=KS))
items.append(R("Ultrazvukový měřič vzdálenosti", "HC-SR04", have=4, um=RB, krab="Druhá krabice", vz="„oči Wall-E“, v ESD obalech",
               ds="senzory/vzdalenost/HC-SR04.pdf", zdroj="Nákup 2025"))

# =====================================================================  sloupce hlavního listu
COLS = [  # klíč, nadpis, šířka
    ("pol", "Položka", 32), ("model", "Typ / model", 22), ("exp", "Experiment", 12), ("cast", "Část", 11),
    ("need", "Potřeba ks", 8), ("have", "Máme ks", 8), ("chybi", "Chybí ks", 8), ("stav", "Stav", 13),
    ("buy", "Koupit ks", 8), ("cena", "Cena/ks", 9), ("celkem", "Celkem", 10), ("url", "Odkaz (obchod)", 12),
    ("um", "Umístění", 14), ("krab", "Krabice", 20), ("ch", "Chlívek", 8), ("vz", "Jak vypadá", 30),
    ("pozn", "Poznámka", 44), ("ds", "Datasheet", 11), ("zdroj", "Ze soupisu", 16),
]
C = {k: L(i) for i, (k, _, _) in enumerate(COLS, 1)}  # klíč -> písmeno sloupce
NC = len(COLS)
# pomocné sloupce (skryté): číslo řádku, pokud položka patří do podlistu
HELP = {
    "Experimenty": f'IF({C["exp"]}{{r}}<>"",ROW(),"")',
    "Nákup": f'IF(OR({C["stav"]}{{r}}="Koupit",{C["stav"]}{{r}}="Objednáno"),ROW(),"")',
    "Robobedna": f'IF({C["um"]}{{r}}="{RB}",ROW(),"")',
    "Krabička se senzory": f'IF({C["krab"]}{{r}}="{KS}",ROW(),IF({C["zdroj"]}{{r}}="{KS}",ROW(),""))',
    "Mimo simulaci": f'IF({C["um"]}{{r}}="{MIMO}",ROW(),"")',
}
HCOL = {name: L(NC + 2 + i) for i, name in enumerate(HELP)}   # jeden prázdný sloupec mezera
FIRST = 5

# =====================================================================  1. Návod
ws = wb.active
ws.title = "Návod"
title(ws, "Inventura robobedny – Expedice Mars", "Jak s tabulkou pracovat (stav k 11/2026)")
rows = [
    ("Princip", ""),
    ("Seznam", "HLAVNÍ LIST. Jsou v něm všechny věci – v robobedně, mimo simulaci i ty, které se teprve kupují. "
               "Měnit se smí JEN tady. Nová věc = nový řádek dole v Seznamu (vzorce jsou připravené do řádku 400)."),
    ("Ostatní listy", "Jsou jen pohledy vytažené ze Seznamu vzorci – nic do nich nepište, přepíšou se. Každý řádek má "
                      "odkaz „upravit“, který skočí na daný řádek v Seznamu."),
    ("Experimenty", "Vše, co má vyplněný sloupec Experiment (Rover / Zavlažování / Oba)."),
    ("Nákup", "Vše se stavem Koupit nebo Objednáno. Až věc dorazí, přepište v Seznamu stav na Máme (a doplňte Máme ks "
              "a Umístění) – z Nákupu sama zmizí. Když v Seznamu změníte Máme → Koupit (a vyplníte Koupit ks), "
              "objeví se v Nákupu."),
    ("Robobedna", "Vše s Umístěním Robobedna."),
    ("Krabička se senzory", "Vše, co je (nebo bylo) v průhledné krabičce se senzory."),
    ("Mimo simulaci", "Vše s Umístěním Mimo simulaci."),
    ("", ""),
    ("Barvy stavu", ""),
    ("Máme", "kus je v robobedně a je zkontrolovaný"),
    ("Koupit", "chybí, kupujeme my → objeví se v listu Nákup"),
    ("Objednáno", "objednané, čeká se na doručení (zůstává v Nákupu)"),
    ("Zajistí Jirka", "chybí, ale nekupujeme ho my – přinese Jirka"),
    ("Ověřit", "nevíme jistě – zkontrolovat fyzicky"),
    ("", ""),
    ("Barvy experimentu", ""),
    ("Rover", ""), ("Zavlažování", ""), ("Oba", ""),
    ("", ""),
    ("Datasheety", DS + "README.md"),
    ("Datasheety podle experimentů", GH + "datasheets-experimenty/README.md"),
    ("Chlívky krabičky", "Krabička se senzory: písmena = řádky shora dolů, čísla = sloupce zleva doprava (A1 = levý horní). "
                         "Kdo ji rozhází, toho autor zabije."),
    ("Nahrazeno – nekupovat", "L298N → BTS7960B, ESP8266 → ESP32-S3, žluté TT motory → 25GA-370 12 V, BMP180 → BMP280, "
                              "síťový zdroj 12 V → powerbanka + modul USB-C PD."),
]
colors = dict(STAV_COL, **EXP_COL)
for i, (a, b) in enumerate(rows, 4):
    ca, cb = ws.cell(i, 1, a), ws.cell(i, 2, b)
    ca.font = Font(bold=True, size=12, color="38485C") if (b == "" and a) else Font(bold=True)
    if a in colors:
        ca.fill = F(colors[a])
    if b.startswith("http"):
        cb.value, cb.hyperlink, cb.font = b.replace("https://", ""), b, LINK
    cb.alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 28
ws.column_dimensions["B"].width = 110

# =====================================================================  2. Seznam (master)
ws = wb.create_sheet("Seznam")
title(ws, "Seznam – hlavní list všech věcí",
      "Jediné místo, kde se data mění. Ostatní listy se z něj počítají. Stav, Experiment a Umístění vybírejte ze seznamu.")
header(ws, 4, [h for _, h, _ in COLS], [w for _, _, w in COLS])
for name, col in HCOL.items():
    ws.cell(4, ws[col + "1"].column, "→ " + name).font = Font(italic=True, color="999999")
    ws.column_dimensions[col].hidden = True
for i, it in enumerate(items):
    r = FIRST + i
    for j, (k, _, _) in enumerate(COLS, 1):
        c = ws.cell(r, j)
        c.border = BORDER
        c.alignment = Alignment(vertical="top", wrap_text=k in ("pol", "pozn", "vz", "model", "krab"))
        if k in ("chybi", "celkem"):
            continue
        v = it[k]
        if v is None or v == "":
            continue
        c.value = v
        if k in ("url", "ds"):
            c.hyperlink = v
            c.font = LINK
    ws.cell(r, 1).font = Font(bold=True)
for r in range(FIRST, MAXR + 1):
    g = ws[f'{C["chybi"]}{r}']
    g.value = f'=IF({C["need"]}{r}="","",MAX(0,{C["need"]}{r}-N({C["have"]}{r})))'
    k = ws[f'{C["celkem"]}{r}']
    k.value = f'=IF(OR({C["buy"]}{r}="",{C["cena"]}{r}=""),"",{C["buy"]}{r}*{C["cena"]}{r})'
    for cc in (C["cena"], C["celkem"]):
        ws[f"{cc}{r}"].number_format = '#,##0 "Kč"'
    for name, col in HCOL.items():
        ws[f"{col}{r}"] = "=" + HELP[name].format(r=r)
last_item = FIRST + len(items) - 1
rng = lambda k: f'{C[k]}{FIRST}:{C[k]}{MAXR}'


def add_list(ws, ref, values):
    dv = DataValidation(type="list", formula1='"' + ",".join(values) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(ref)


add_list(ws, rng("stav"), STAVY)
add_list(ws, rng("exp"), ["Rover", "Zavlažování", "Oba"])
add_list(ws, rng("um"), [RB, MIMO])
full = f"A{FIRST}:{L(NC)}{MAXR}"
for s, col in STAV_COL.items():
    ws.conditional_formatting.add(f'{C["stav"]}{FIRST}:{C["stav"]}{MAXR}',
                                  FormulaRule(formula=[f'${C["stav"]}{FIRST}="{s}"'], fill=CF(col)))
for e, col in EXP_COL.items():
    ws.conditional_formatting.add(f'{C["exp"]}{FIRST}:{C["exp"]}{MAXR}',
                                  FormulaRule(formula=[f'${C["exp"]}{FIRST}="{e}"'], fill=CF(col)))
ws.conditional_formatting.add(f'{C["chybi"]}{FIRST}:{C["chybi"]}{MAXR}',
                              FormulaRule(formula=[f'N(${C["chybi"]}{FIRST})>0'], font=Font(bold=True, color="C00000")))
ws.conditional_formatting.add(f'{C["um"]}{FIRST}:{C["um"]}{MAXR}',
                              FormulaRule(formula=[f'${C["um"]}{FIRST}="{MIMO}"'], fill=CF(GREY), font=Font(color="808080")))
ws.freeze_panes = f"B{FIRST}"
ws.auto_filter.ref = f"A4:{L(NC)}{MAXR}"
ws.sheet_properties.tabColor = "38485C"


# =====================================================================  podlisty (pohledy)
def view(name, sub, cols, extra=None, tab=None):
    """cols: list (nadpis, klíč nebo speciální, šířka). Sloupec A = skryté číslo řádku v Seznamu."""
    v = wb.create_sheet(name)
    title(v, name, sub + "  Needitujte – data se mění v listu Seznam (odkaz „upravit“).")
    heads = ["řádek"] + [h for h, _, _ in cols] + ["Upravit"]
    header(v, 4, heads, [6] + [w for _, _, w in cols] + [9])
    v.column_dimensions["A"].hidden = True
    hc = HCOL[name]
    for r in range(FIRST, FIRST + VIEWR):
        n = r - FIRST + 1
        v[f"A{r}"] = f'=IFERROR(SMALL(Seznam!${hc}${FIRST}:${hc}${MAXR},{n}),"")'
        for j, (_, k, _) in enumerate(cols, 2):
            c = v.cell(r, j)
            c.alignment = Alignment(vertical="top", wrap_text=k in ("pol", "pozn", "vz", "model", "krab"))
            if k in ("url", "ds"):
                src = f"INDEX(Seznam!${C[k]}:${C[k]},$A{r})"
                c.value = f'=IF($A{r}="","",IF({src}="","",HYPERLINK({src},"{"odkaz" if k == "url" else "datasheet"}")))'
                c.font = LINK
            else:
                src = f"INDEX(Seznam!${C[k]}:${C[k]},$A{r})"
                c.value = f'=IF($A{r}="","",IF({src}="","",{src}))'
            if k in ("cena", "celkem"):
                c.number_format = '#,##0 "Kč"'
        e = v.cell(r, len(cols) + 2)
        e.value = f'=IF($A{r}="","",HYPERLINK("#Seznam!A"&$A{r},"upravit"))'
        e.font = LINK
    lastc = L(len(cols) + 2)
    data = f"B{FIRST}:{lastc}{FIRST + VIEWR - 1}"
    for row in v.iter_rows(min_row=FIRST, max_row=FIRST + VIEWR - 1, min_col=2, max_col=len(cols) + 2):
        for c in row:
            c.border = BORDER
    keys = [k for _, k, _ in cols]
    if "stav" in keys:
        sc = L(keys.index("stav") + 2)
        for s, col in STAV_COL.items():
            v.conditional_formatting.add(f"{sc}{FIRST}:{sc}{FIRST + VIEWR - 1}",
                                         FormulaRule(formula=[f'${sc}{FIRST}="{s}"'], fill=CF(col)))
    if "exp" in keys:
        ec = L(keys.index("exp") + 2)
        for e_, col in EXP_COL.items():
            v.conditional_formatting.add(f"{ec}{FIRST}:{ec}{FIRST + VIEWR - 1}",
                                         FormulaRule(formula=[f'${ec}{FIRST}="{e_}"'], fill=CF(col)))
    if "um" in keys:
        uc = L(keys.index("um") + 2)
        skip = {keys.index(k) + 2 for k in ("exp", "stav") if k in keys}
        for j in range(2, len(cols) + 2):
            if j in skip:
                continue
            v.conditional_formatting.add(f"{L(j)}{FIRST}:{L(j)}{FIRST + VIEWR - 1}",
                                         FormulaRule(formula=[f'${uc}{FIRST}="{MIMO}"'], fill=CF(GREY),
                                                     font=Font(color="808080")))
    if "chybi" in keys:
        cc = L(keys.index("chybi") + 2)
        v.conditional_formatting.add(f"{cc}{FIRST}:{cc}{FIRST + VIEWR - 1}",
                                     FormulaRule(formula=[f'N(${cc}{FIRST})>0'], font=Font(bold=True, color="C00000")))
    v.freeze_panes = f"C{FIRST}"
    if tab:
        v.sheet_properties.tabColor = tab
    if extra:
        extra(v)
    return v


SR = f"Seznam!${C['stav']}${FIRST}:${C['stav']}${MAXR}"
ER = f"Seznam!${C['exp']}${FIRST}:${C['exp']}${MAXR}"
KR = f"Seznam!${C['celkem']}${FIRST}:${C['celkem']}${MAXR}"


def exp_summary(v):
    col = 15
    v.cell(4, col, "Souhrn stavů").font = Font(bold=True, size=12)
    v.cell(5, col, "Stav").font = Font(bold=True)
    for j, e in enumerate(["Rover", "Zavlažování", "Oba"], 1):
        v.cell(5, col + j, e).font = Font(bold=True)
        v.cell(5, col + j).fill = F(EXP_COL[e])
    for i, s in enumerate(STAVY, 6):
        v.cell(i, col, s).fill = F(STAV_COL[s])
        for j, e in enumerate(["Rover", "Zavlažování", "Oba"], 1):
            v.cell(i, col + j, f'=COUNTIFS({SR},"{s}",{ER},"{e}")')
    for j, w in enumerate([14, 9, 12, 7]):
        v.column_dimensions[L(col + j)].width = w


def nakup_summary(v):
    col = 13
    v.column_dimensions[L(col)].width = 26
    v.column_dimensions[L(col + 1)].width = 12
    v.cell(4, col, "Souhrn").font = Font(bold=True, size=12)
    rows_ = [("Celkem (Koupit + Objednáno)", f'=SUMIFS({KR},{SR},"Koupit")+SUMIFS({KR},{SR},"Objednáno")'),
             ("Zbývá koupit (Koupit)", f'=SUMIFS({KR},{SR},"Koupit")'),
             ("Objednáno", f'=SUMIFS({KR},{SR},"Objednáno")')]
    for i, (a, f) in enumerate(rows_, 5):
        v.cell(i, col, a).font = Font(bold=i == 5)
        c = v.cell(i, col + 1, f)
        c.number_format = '#,##0 "Kč"'
        c.font = Font(bold=i == 5)
    v.cell(9, col, "Položky bez ceny (microSD karta) se kupují jinde.").font = Font(italic=True, color="666666")
    v.cell(10, col, "Koupeno? → v Seznamu změnit Stav na Máme.").font = Font(italic=True, color="666666")


view("Experimenty", "Vše, co potřebují návody Rover a Zavlažování (verze 11/2026).",
     [("Experiment", "exp", 12), ("Část", "cast", 11), ("Položka", "pol", 32), ("Typ / model", "model", 22),
      ("Potřeba ks", "need", 8), ("Máme ks", "have", 8), ("Chybí ks", "chybi", 8), ("Stav", "stav", 13),
      ("Krabice", "krab", 18), ("Poznámka", "pozn", 44), ("Datasheet", "ds", 10)],
     extra=exp_summary, tab="6AA84F")
view("Nákup", "Vše se stavem Koupit nebo Objednáno. Ceny z dratek.cz (11/2026), mohou se změnit.",
     [("Experiment", "exp", 12), ("Položka", "pol", 34), ("Typ / model", "model", 20), ("Ks", "buy", 6),
      ("Cena/ks", "cena", 10), ("Celkem", "celkem", 10), ("Odkaz", "url", 8), ("Stav", "stav", 12),
      ("Poznámka", "pozn", 44)],
     extra=nakup_summary, tab="CC0000")
view("Robobedna", "Vše, co fyzicky leží v robobedně.",
     [("Krabice", "krab", 22), ("Chlívek", "ch", 8), ("Položka", "pol", 32), ("Typ / model", "model", 20),
      ("Ks", "have", 6), ("Experiment", "exp", 12), ("Jak vypadá", "vz", 34), ("Poznámka", "pozn", 40),
      ("Datasheet", "ds", 10)], tab="3C78D8")
view("Krabička se senzory", "Průhledná krabička s přihrádkami. Chlívky: písmena = řádky shora, čísla = sloupce zleva.",
     [("Chlívek", "ch", 8), ("Položka", "pol", 30), ("Typ / model", "model", 20), ("Ks", "have", 6),
      ("Umístění", "um", 14), ("Krabice teď", "krab", 18), ("Experiment", "exp", 12), ("Jak vypadá", "vz", 36),
      ("Poznámka", "pozn", 34), ("Datasheet", "ds", 10)], tab="8E7CC3")
view("Mimo simulaci", "Co nezůstalo v robobedně a na simulaci se nepoužije.",
     [("Krabice", "krab", 20), ("Chlívek", "ch", 8), ("Položka", "pol", 30), ("Typ / model", "model", 20),
      ("Ks", "have", 6), ("Jak vypadá", "vz", 36), ("Poznámka", "pozn", 34), ("Datasheet", "ds", 10)], tab="999999")

for w in wb:
    w.sheet_view.zoomScale = 110
wb.active = 1
wb.save(OUT)
print("ok", OUT, "položek:", len(items))
