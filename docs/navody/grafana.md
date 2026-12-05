# Jak používat Grafanu při potížích

Grafana na heliosu hlídá každých 15 sekund, jestli odpovídají všechny servery a služby. Při potížích je to **nejrychlejší první krok**.

## Otevření

1. V prohlížeči otevři **<http://10.20.0.17>** (jde jen ze sítě velitelství).
2. Přihlas se jako `admin`. Heslo je na heliosu, viz [Helios](../infrastruktura/helios.md#pristup).
3. Vlevo klikni na **Dashboardy** → složka **Správa sítě** → **Ostrovní síť – dostupnost**.

## Jak číst dashboard dostupnosti

- **Stroje (ping)**: každý server má dlaždici. **Zelená OK** znamená, že odpovídá. **Červená NEDOSTUPNÉ** znamená, že neodpovídá.
- **Služby**: jestli běží konkrétní programy (DNS, MQTT, webové stránky Proxmoxu a OPNsense).
- **Historie dostupnosti**: pruh pro každý stroj v čase. Červený úsek ukazuje, **kdy** přesně výpadek začal.

!!! tip "Co dělat s červenou dlaždicí"
    Podívej se, který stroj je červený, a jdi rovnou do odpovídající části stromu [Co dělat, když…](../co-delat-kdyz/index.md).

## Další užitečné dashboardy

| Dashboard | Kdy se hodí |
|---|---|
| **Mise – posádka → Přehled mise** | jestli jsou skafandry a rover online a posílají hodnoty |
| **Správa sítě → MQTT broker a toky dat** | kdy naposledy poslal data který skafandr |
| **Správa sítě → Server – detail** | jestli helios nemá plný disk nebo paměť |

!!! note "Když se Grafana neotevře"
    Pak nefunguje helios nebo síť. Pokračuj ve stromu: [Grafana nejde](../co-delat-kdyz/grafana.md).
