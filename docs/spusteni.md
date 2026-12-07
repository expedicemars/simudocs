# Zapnutí a pořadí startu

Postup po [zapojení](zapojeni.md). Všechno se spouští samo, jen je potřeba počkat.

## 1. Zapni server

1. Zapni server tlačítkem vpředu.
2. Na předním displeji smaž staré chyby: prostřední tlačítko → úplně doprava → **hide all**.

## 2. Počkej, až všechno naběhne (asi 10 minut)

Proxmox po startu sám zapne virtuální stroje v tomto pořadí:

| Pořadí | Stroj | Naběhne za | Co tím začne fungovat |
|---|---|---|---|
| 1 | Proxmox | 2–3 min | web <https://10.20.0.2:8006> |
| 2 | **Cerberus** (OPNsense) | +1–2 min | síť, adresy (DHCP), internet |
| 3 | **Centauri** (AD, DNS) | +3–5 min | přihlašování na počítače, jména `.emmc` |
| 3 | **Langara** (aplikace, MQTT) | +1–2 min | skafandry a rover |
| 3 | **Nova** | +1 min | weby `chat.emmc`, `kamery.emmc`, `files.emmc`, `grafana.emmc` a přístup zvenku |
| – | **helios** (Grafana) | **nespustí se sám!** | Grafana |

!!! warning "helios je potřeba zapnout ručně"
    helios zatím nemá zapnuté automatické spuštění. V Proxmoxu na něj klikni a dej **Start** (návod: [Jak na Proxmox](navody/proxmox.md)). Trvalá oprava: helios → *Options → Start at boot → Yes*.

## 3. Zkontroluj, že všechno funguje

Pokračuj na [Kontrolu po zapnutí](kontrola.md).
