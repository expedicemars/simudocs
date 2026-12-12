# Kontrola po zapnutí

Projdi body odshora. U každého je odkaz, co dělat, když nesedí.

## Servery

- [ ] Počítač ve velitelství má adresu `10.20.0.…` (příkaz `ipconfig`, viz [příkazový řádek](navody/prikazovy-radek.md)) → jinak [Nefunguje síť](co-delat-kdyz/nejde-sit.md)
- [ ] Otevře se Proxmox <https://10.20.0.2:8006> a stroje **Cerberus, Centauri, Langara, Nova, helios** mají zelenou šipku → jinak je spusť ([Jak na Proxmox](navody/proxmox.md))
- [ ] Otevře se Grafana <http://10.20.0.17> → jinak [Grafana nejde](co-delat-kdyz/grafana.md)
- [ ] V Grafaně, dashboard **Ostrovní síť – dostupnost**, je všechno zelené → jinak podle červené dlaždice v [Co dělat, když…](co-delat-kdyz/index.md)

## Síť a služby

- [ ] Funguje internet ve velitelství (otevře se třeba <https://www.seznam.cz>) → jinak [Není internet](co-delat-kdyz/internet.md)
- [ ] `nslookup chat.emmc` vrátí `10.20.0.254` → jinak [Nejdou jména](co-delat-kdyz/dns.md)
- [ ] Otevře se <http://chat.emmc> → jinak [Web (chat, kamery, soubory) nejde](co-delat-kdyz/nova.md)
- [ ] Tablet posádky dostane adresu `10.30.0.…` a otevře chat → jinak [Síť posádky](co-delat-kdyz/posadka.md)

- [ ] Na tabletu posádky **nejde** internet (např. <https://www.seznam.cz>), ale jde <http://kamery.emmc> → jinak [OPNsense – firewall](infrastruktura/opnsense.md#firewall-co-kdo-smi)
- [ ] Ping z velitelství na `10.20.0.11` je pod 100 ms → jinak [Síť je pomalá](co-delat-kdyz/sit-pomala.md)

## Mise

- [ ] V ISSEM (<http://chat.emmc>) jsou zapnuté potřebné moduly a jde přihlášení do `/admin`
- [ ] Na <http://kamery.emmc> jsou vidět obě kamery
- [ ] Mumble na `10.20.0.11:64738` (kanál EVA) – základna slyší skafandr a skafandr základnu

- [ ] V Grafaně, dashboard **Přehled mise**, jsou zapnuté skafandry **ONLINE** a ukazují hodnoty → jinak [Skafandr nemá spojení](co-delat-kdyz/skafandry.md)
- [ ] Rover je **ONLINE** a reaguje na testovací ovladač → jinak [Rover nejede](co-delat-kdyz/rover.md)

Když je všechno odškrtnuté, simulátor je připravený. 🚀
