# Příkazový řádek: ping, ipconfig, nslookup

Ve stromu „Co dělat, když…“ občas napíšeme příkaz. Píše se do **příkazového řádku** ve Windows.

## Otevření

1. Stiskni klávesu **Windows**.
2. Napiš `cmd` a stiskni **Enter**.
3. Otevře se černé okno. Do něj napiš příkaz a stiskni **Enter**.

## `ipconfig` – jakou adresu má můj počítač

```
ipconfig
```

Najdi řádek **Adresa IPv4** (anglicky *IPv4 Address*) u adaptéru, kterým jsi připojený (Wi-Fi nebo Ethernet):

```
Adresa IPv4 . . . . . . . . . . . : 10.20.0.123
```

- Začíná **`10.20.0.`** → jsi v síti velitelství. To je správně.
- Začíná **`169.254.`** nebo adresa chybí → počítač nedostal adresu, síť nefunguje.
- Začíná jinak (např. `192.168.`) → jsi připojený k jiné síti.

## `ping` – odpovídá mi daný stroj?

```
ping 10.20.0.1
```

| Vidíš | Znamená |
|---|---|
| `Odpověď od 10.20.0.1: bajty=32 čas<1ms TTL=64` | stroj odpovídá ✅ |
| `Vypršel časový limit žádosti.` | stroj neodpovídá ❌ |
| `Cílový hostitel není dostupný.` | stroj neodpovídá ❌ |

Ping se po 4 pokusech sám zastaví.

## `nslookup` – funguje překlad jmen (DNS)?

```
nslookup chat.emmc
```

Správně vypadá takhle (důležitý je řádek *Address* úplně dole):

```
Název:    chat.emmc
Address:  10.20.0.254
```

Když uvidíš `*** ... nemůže najít chat.emmc` nebo `Vypršel časový limit`, DNS nefunguje.

## Užitečné adresy

| Adresa | Co to je |
|---|---|
| `10.20.0.1` | router (OPNsense) |
| `10.20.0.2` | Proxmox |
| `10.20.0.11` | Langara (aplikace, MQTT) |
| `10.20.0.16` | Centauri (AD, DNS) |
| `10.20.0.17` | helios (Grafana) |
| `10.20.0.254` | Nova (webová brána: chat, kamery, soubory, Grafana) |
| `8.8.8.8` | server na internetu (Google) – na zkoušku internetu |
