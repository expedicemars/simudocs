# Datasheety podle experimentů

Výběr z [../datasheets/](../datasheets/README.md) jen pro součástky, které jsou
v inventuře (`Inzenyr krabicky inventura.xlsx`) označené pro daný experiment
(sloupce **Rover?** a **Zavlazovani?**). Soubory jsou kopie, git je ukládá jen
jednou, takže repo nezvětšují.

## Rover – [rover/](rover/)

| Součástka | Stav podle inventury | Datasheet |
|---|---|---|
| BMP280 – tlak, teplota | RoverPytlík | [BMP280_Bosch.pdf](rover/BMP280_Bosch.pdf) |
| BME280 – tlak, teplota, vlhkost | RoverPytlík | [BME280_Bosch.pdf](rover/BME280_Bosch.pdf) |
| DHT22 / AM2302 | RoverPytlík | [DHT22_AM2302_Aosong.pdf](rover/DHT22_AM2302_Aosong.pdf) |
| LM35 – analogová teplota | CF3 | [LM35_TI.pdf](rover/LM35_TI.pdf) |
| BNO085 – IMU | D2 | [BNO085_CEVA.pdf](rover/BNO085_CEVA.pdf) |
| Fotorezistor GL5549 | chybí | [GL55xx_fotorezistor_GL5549.pdf](rover/GL55xx_fotorezistor_GL5549.pdf) |
| microSD čtečka | chybí | [SN74LVC125A_microSD_modul.pdf](rover/SN74LVC125A_microSD_modul.pdf) |
| L298N – driver motorů | koupí se nové | [L298N_ST.pdf](rover/L298N_ST.pdf) |
| BTS7960B – H-můstek pro silné motory | koupit | [BTS7960_modul.pdf](rover/BTS7960_modul.pdf) |
| Arduino Uno (klon CH340) | nepřineseno | [datasheet](rover/Arduino_Uno_R3_datasheet.pdf), [schéma](rover/Arduino_Uno_R3_schema.pdf), [ATmega328P](rover/ATmega328P_Microchip.pdf), [CH340](rover/CH340_USB-serial_WCH.pdf) |
| ESP8266 NodeMCU v3 | nepřineseno | [ESP8266EX_Espressif.pdf](rover/ESP8266EX_Espressif.pdf), [CH340](rover/CH340_USB-serial_WCH.pdf) |

Bez datasheetu: Hallův senzor TLE4905L (PDF nešlo stáhnout, viz
[../datasheets/README.md](../datasheets/README.md)), mikrofon MCE101, žluté TT
motory, DC motory 25GA-370, breadboard, powerbanka.

## Zavlažování – [zavlazovani/](zavlazovani/)

| Součástka | Stav podle inventury | Datasheet |
|---|---|---|
| L298N – driver motorů | koupí se nové | [L298N_ST.pdf](zavlazovani/L298N_ST.pdf) |
| BTS7960B – H-můstek | koupit | [BTS7960_modul.pdf](zavlazovani/BTS7960_modul.pdf) |
| DRV8825 – driver krokového motoru | chybí | [DRV8825_TI.pdf](zavlazovani/DRV8825_TI.pdf) |
| Arduino Uno (klon CH340) | nepřineseno | [datasheet](zavlazovani/Arduino_Uno_R3_datasheet.pdf), [schéma](zavlazovani/Arduino_Uno_R3_schema.pdf), [ATmega328P](zavlazovani/ATmega328P_Microchip.pdf), [CH340](zavlazovani/CH340_USB-serial_WCH.pdf) |

Bez datasheetu: čerpadla (4 ks, 1 dokoupit), trubičky, krokový motor,
kondenzátory 100 µF, breadboard, powerbanka, šroubovnice.
