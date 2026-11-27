# Datasheety podle experimentů

Výběr z [../datasheets/](../datasheets/README.md) pro součástky, které používají
návody k experimentům (`experimenty/`). Soubory jsou kopie, git je ukládá jen
jednou, takže repo nezvětšují. Stav jednotlivých kusů (máme / koupit) je
v inventuře `experimenty/Inventura_robobedna.xlsx`.

## Rover – [rover/](rover/)

| Součástka | Použití v návodu | Datasheet |
|---|---|---|
| ESP32-S3 N16R8 (modul WROOM-1) | WiFi a ovládání motorů | [čip ESP32-S3](rover/ESP32-S3_Espressif.pdf), [modul WROOM-1](rover/ESP32-S3-WROOM-1_modul_Espressif.pdf) |
| Arduino Uno (klon CH340) | senzory a zápis na SD | [datasheet](rover/Arduino_Uno_R3_datasheet.pdf), [schéma](rover/Arduino_Uno_R3_schema.pdf), [ATmega328P](rover/ATmega328P_Microchip.pdf), [CH340](rover/CH340_USB-serial_WCH.pdf) |
| BTS7960B – H-můstek 43 A (2 ks) | pohon, každý můstek jedna strana | [BTS7960_modul.pdf](rover/BTS7960_modul.pdf) |
| BMP280 – tlak, teplota | senzor tlaku (napájení 3,3 V) | [BMP280_Bosch.pdf](rover/BMP280_Bosch.pdf) |
| AM2302 / DHT22 – teplota, vlhkost | senzor teploty a vlhkosti | [DHT22_AM2302_Aosong.pdf](rover/DHT22_AM2302_Aosong.pdf) |
| Fotorezistor GL5549 (PGM5549) | intenzita světla | [GL55xx_fotorezistor_GL5549.pdf](rover/GL55xx_fotorezistor_GL5549.pdf) |
| Čtečka microSD | ukládání dat | [SN74LVC125A_microSD_modul.pdf](rover/SN74LVC125A_microSD_modul.pdf) |

Volitelné (v inventuře u roveru, návod je nepoužívá): [BME280](rover/BME280_Bosch.pdf),
[BNO085](rover/BNO085_CEVA.pdf), [LM35](rover/LM35_TI.pdf).

Bez datasheetu: Hallův senzor TLE4905L (PDF nešlo stáhnout), motory 25GA-370
12 V 130 RPM, modul USB-C PD, powerbanky.

ESP8266 a L298N se už nepoužívají (nahrazené ESP32-S3 a BTS7960B), jejich
datasheety zůstaly jen v [../datasheets/](../datasheets/README.md).

## Zavlažování – [zavlazovani/](zavlazovani/)

| Součástka | Použití v návodu | Datasheet |
|---|---|---|
| Arduino Uno (klon CH340) | řídicí jednotka | [datasheet](zavlazovani/Arduino_Uno_R3_datasheet.pdf), [schéma](zavlazovani/Arduino_Uno_R3_schema.pdf), [ATmega328P](zavlazovani/ATmega328P_Microchip.pdf), [CH340](zavlazovani/CH340_USB-serial_WCH.pdf) |
| BTS7960B – H-můstek (2 ks) | 4 čerpadla, každý polomůstek jedno | [BTS7960_modul.pdf](zavlazovani/BTS7960_modul.pdf) |
| DRV8825 – driver krokového motoru | lineární posun | [DRV8825_TI.pdf](zavlazovani/DRV8825_TI.pdf) |

Bez datasheetu: čerpadla, trubičky, krokový motor, kondenzátor 100 µF,
šroubovice, osciloskop DSO138.
