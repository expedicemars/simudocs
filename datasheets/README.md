# Datasheety

Datasheety k součástkám z inventury krabičky na senzory a robobedny
(`Inzenyr krabicky inventura.xlsx`). Pozice = přihrádka v průhledné krabici
(písmena dolů, čísla doprava od levého horního rohu).

U modulů z Číny (červené/modré destičky) je přiložen datasheet **hlavního čipu**
na desce, protože modul sám dokumentaci nemá.

## Struktura

```
datasheets/
├── senzory/
│   ├── prostredi/      teplota, tlak, vlhkost
│   ├── svetlo-uv/      UV senzor, fotorezistor
│   ├── plyn-puda/      plyn (MQ), půdní vlhkost
│   ├── imu/            akcelerometry/gyroskopy
│   └── vzdalenost/     ultrazvuk, IR
├── drivery-motoru/     H-můstky, stepper drivery
├── mikrokontrolery/    Arduino Uno, ESP32-S3, ESP8266, USB-serial
├── displeje/
├── napajeni/
└── prevodniky-a-moduly/  ADC, relé, SD čtečka, Ethernet
```

## Přehled

| Součástka (z inventury) | Pozice | Soubor |
|---|---|---|
| BME280 – tlak/teplota/vlhkost | B2, E1 | [senzory/prostredi/BME280_Bosch.pdf](senzory/prostredi/BME280_Bosch.pdf) |
| BMP280 – tlak/teplota | B2 | [senzory/prostredi/BMP280_Bosch.pdf](senzory/prostredi/BMP280_Bosch.pdf) |
| DHT22 / AM2302 | B2 | [senzory/prostredi/DHT22_AM2302_Aosong.pdf](senzory/prostredi/DHT22_AM2302_Aosong.pdf) |
| DHT11 | B3 | [senzory/prostredi/DHT11_Aosong.pdf](senzory/prostredi/DHT11_Aosong.pdf) |
| LM35 – analogová teplota | CF3 | [senzory/prostredi/LM35_TI.pdf](senzory/prostredi/LM35_TI.pdf) |
| VEML6075 – UV | B2 | [senzory/svetlo-uv/VEML6075_Vishay.pdf](senzory/svetlo-uv/VEML6075_Vishay.pdf) |
| Fotorezistor PGM5549 (GL5549) | – | [senzory/svetlo-uv/GL55xx_fotorezistor_GL5549.pdf](senzory/svetlo-uv/GL55xx_fotorezistor_GL5549.pdf) |
| FC-22 – únik plynu (deska pro MQ senzory) | EF5 | [senzory/plyn-puda/MQ-2_plynovy_senzor_FC-22.pdf](senzory/plyn-puda/MQ-2_plynovy_senzor_FC-22.pdf) ⚠️ ověřit typ MQ na senzoru |
| HW-390 – kapacitní vlhkost půdy | CF4 | [senzory/plyn-puda/TLC555_TI_pro_HW-390.pdf](senzory/plyn-puda/TLC555_TI_pro_HW-390.pdf) (čip na desce) |
| MPU6050 | D1 | [datasheet](senzory/imu/MPU6050_InvenSense.pdf), [registry](senzory/imu/MPU6050_register-map.pdf) |
| MPU9250 | B1, D1 | [datasheet](senzory/imu/MPU9250_InvenSense.pdf), [registry](senzory/imu/MPU9250_register-map.pdf) |
| BNO085 (Adafruit) | D2 | [senzory/imu/BNO085_CEVA.pdf](senzory/imu/BNO085_CEVA.pdf) |
| HC-SR04 – ultrazvuk | druhá krabice | [senzory/vzdalenost/HC-SR04.pdf](senzory/vzdalenost/HC-SR04.pdf) |
| IR-08H – IR překážka (+ menší varianta) | C2 | [senzory/vzdalenost/LM393_komparator_IR-08H.pdf](senzory/vzdalenost/LM393_komparator_IR-08H.pdf) (komparátor na desce; stejný čip mají i KY moduly mikrofonu) |
| L293DNE | A5 | [drivery-motoru/L293D_TI.pdf](drivery-motoru/L293D_TI.pdf) |
| L298N (LN298, nahrazený BTS7960B) | – | [drivery-motoru/L298N_ST.pdf](drivery-motoru/L298N_ST.pdf) |
| DRV8825 | – | [drivery-motoru/DRV8825_TI.pdf](drivery-motoru/DRV8825_TI.pdf) |
| StepStick (4×, červené) | F2 | [drivery-motoru/A4988_Allegro_StepStick.pdf](drivery-motoru/A4988_Allegro_StepStick.pdf) |
| BTS7960B – H-můstek 43 A | – | [drivery-motoru/BTS7960_modul.pdf](drivery-motoru/BTS7960_modul.pdf) |
| Arduino Uno (klon CH340) | – | [datasheet](mikrokontrolery/Arduino_Uno_R3_datasheet.pdf), [schéma](mikrokontrolery/Arduino_Uno_R3_schema.pdf), [ATmega328P](mikrokontrolery/ATmega328P_Microchip.pdf) |
| ESP32-S3 N16R8 (rover, nahrazuje ESP8266) | – | [čip](mikrokontrolery/ESP32-S3_Espressif.pdf), [modul WROOM-1](mikrokontrolery/ESP32-S3-WROOM-1_modul_Espressif.pdf) |
| ESP8266 NodeMCU v3 (už se nepoužívá) | – | [mikrokontrolery/ESP8266EX_Espressif.pdf](mikrokontrolery/ESP8266EX_Espressif.pdf) |
| HW-597 (USB „bootloader“) + USB klonů | A6 | [mikrokontrolery/CH340_USB-serial_WCH.pdf](mikrokontrolery/CH340_USB-serial_WCH.pdf) ⚠️ ověřit čip na desce |
| OLED displej nfp13155-61AY | A4 | [displeje/SSD1306_OLED_radic.pdf](displeje/SSD1306_OLED_radic.pdf) ⚠️ předpoklad řadiče SSD1306 |
| AMS1117 + YwRobot Power MB V2 | E1, CD5 | [napajeni/AMS1117_stabilizator.pdf](napajeni/AMS1117_stabilizator.pdf) |
| ADS1115 – ADC na I²C | B1 | [prevodniky-a-moduly/ADS1115_TI.pdf](prevodniky-a-moduly/ADS1115_TI.pdf) |
| Relé (modrá kostka) | B4 | [prevodniky-a-moduly/SRD-05VDC-SL-C_rele_Songle.pdf](prevodniky-a-moduly/SRD-05VDC-SL-C_rele_Songle.pdf) |
| microSD čtečka | – | [prevodniky-a-moduly/SN74LVC125A_microSD_modul.pdf](prevodniky-a-moduly/SN74LVC125A_microSD_modul.pdf) (převodník úrovní na modulu) |
| HR911105A (RJ45 konektor) | CD6 | [prevodniky-a-moduly/ENC28J60_Ethernet_HR911105A.pdf](prevodniky-a-moduly/ENC28J60_Ethernet_HR911105A.pdf) ⚠️ pokud je na desce ENC28J60 |

## Chybí / neidentifikováno

| Položka | Pozice | Proč chybí |
|---|---|---|
| Driver 2PH64011A (zelený, 4 LED) | A1, A2 | Označení nikde nedohledáno – podívat se na čip na desce |
| YF08E13K | B1 | Neidentifikováno |
| TLE4905L – Hallův senzor | CF3 | Infineon PDF nejde stáhnout automaticky; [produktová stránka](https://www.infineon.com/cms/de/product/sensor/magnetic-sensors/magnetic-position-sensors/magnetic-switches/tle4905l) |
| HR911105A samotný konektor | CD6 | Výrobce (HanRun) nemá veřejný PDF; [LCSC C12074](https://www.lcsc.com/product-detail/C12074.html) |
| Segmentové displeje | A3 | Neznámý typ |
| Piezo, tlačítko, náklonoměr, laser, mikrofony, IR dioda, „ampule“ (KY-0xx moduly) | C1, CF3 | Jednoduché moduly bez datasheetu |
| Motory (TT žluté, JGA25-370), čerpadlo, powerbanka | – | Bez datasheetu, parametry viz odkazy v inventuře |
