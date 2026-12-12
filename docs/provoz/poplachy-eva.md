# Poplachy, EVA a ECLSS

Co musí umět orgové na místě, když je poplach nebo výstup (EVA), **bez vzdáleného IT**. Sepsáno podle zkušeností z EM26.

## Skafandry – bezpečnost

!!! danger "Dýchání"
    Helmu nasazovat **až po zapojení vzduchotechniky**, ověření, že z hadice fouká vzduch, a nasazení hadice na helmu. Když ventilace přestane fungovat nebo se hůř dýchá, **okamžitě sundat helmu** a nechat kolegu zkontrolovat.

- Kabely USB zapojovat přesně podle manuálu. **USB kabel z helmy nikdy do powerbanky**, jinak nefunguje osvětlení a část systému.
- Doporuč posádce čepici pod helmu.

## Počítač skafandru (náramek)

| Co | Jak |
|---|---|
| Spuštění podpory života | projít checklist v rozhraní a stisknout **Start EVA** |
| Utišení alarmu | stisk **bílého tlačítka** |
| Vypnutí po návratu | **podržet bílé tlačítko 5 s** |

Na EM26 při nočním poplachu náramek skafandru 2 hlásil chybu a po checklistu nešel zapnout EVA. Před misí to otestovat.

## Rozhraní skafandrů (kyslík)

Web <http://10.20.0.11:8080> (z velitelství). Tady se nastavuje **čas kyslíku** pro každý skafandr a jde ho za běhu přidat nebo ubrat. Na EM26 to bylo 25 min na poplach a 1 h 11 min na EVA.

!!! warning "Musí to umět orgové na místě"
    Při nočním poplachu (01:30) se přidělení vzduchu řešilo se vzdáleným IT. Než začne mise, ať si to každá hlídka jednou vyzkouší.

## Mumble (hlas)

1. Na PC se sluchátky spusť `MumblePortable` (musí být nainstalovaný předem).
2. Server `10.20.0.11`, port `64738`, heslo zná správce.
3. Všichni (základna i skafandry) do kanálu **EVA**.
4. Na skafandru se sluchátka zapojují do **modulu s prostorovým světlem**, na boku helmy je tlačítko **Push-to-Talk**.

Potíže: skafandr jen pípne a je ticho → pevně zapoj audio jack. Skafandr je potichu → zvyš mu hlasitost v Mumble na základně. Víc v [Jeden skafandr nemá spojení](../co-delat-kdyz/skafandry-jeden.md).

## Síť během poplachu a EVA

- **Kameru v biolabu odpojí všichni orgové** (i vzdálení), ostatní kamery na kvalitu **Nízká**. Skafandry potřebují kapacitu sítě.
- Na EVA venku zapoj [venkovní AP](../zapojeni.md#venkovni-wifi-na-eva) **předem**, ne až těsně před výstupem.

## Průběh EVA

- Výstupový tým nese výstupové vybavení a **obě vlajky** (nahoře na skříni). Nevyužité vybavení se bere zpátky do lodi.
- Záznam: libovolný fotoaparát, ze kterého jdou stáhnout fotky do PC. Kamera je volitelná.
- Přetlaková komora: výstupový tým čeká v komoře se zatemněnými helmami, zbytek posádky je zamčený v řídicím modulu. Clony se sundávají i nasazují **na pokyn EMMC**.
- Před hlavní EVA se osvědčil **cvičný poplach** den předem večer, aby se posádka seznámila se skafandry.

## Poplachy z EM26 (lokace)

| Poplach | Kde | Poznámka |
|---|---|---|
| Oxygenátor | malé venkovní okno ve výšce ~2 m; oxygenátory jsou dva, poškozený je ten **blíž ke vstupu** | 0,5m tyč zaseknutá v okně, výstup 1 člena se zakrytým hledím, jištění lanem min. 6 m zevnitř, venku vodicí lano po levici u vstupu. Posádka oxygenátor hledala u země a ve velitelském modulu. Vodicí lano musí být celé a nesmí na něm viset nářadí. |
| Větrací šachta | na zemi vpravo od hlavního palubního počítače pod pláštěm lodi | |
| Požáry + CO₂ filtr | filtr pod hlavním stolem | při uzavření 5 lidí v biolabu je tam rychle horko |

## ECLSS

Posádka zadává příkazy do **terminálu v modulu M4 ECLSS** v ISSEM (ne do chatu). Orgové vyvolávají poruchy v adminu ISSEM.

| Porucha | Vyvolání (EMMC) | Oprava (posádka) | Hodnota po opravě |
|---|---|---|---|
| LPOT | `stlpotf` | `stlpot` | `lpot_rpm: 5150`, `lpot_psia: 394` |
| POGO | `repogo:false` | `repogo:true` | `pogo: true` |
| Teplota kabiny | `tempfail` | `tempres` | `temperature: 20` |
| LH2 | `stlh2f` | `stlh2s` | `lh2_psia: 40` |
| Purge sequence | `setpsm:true` | `setpsm:false` | `purge_sequence: false` |

!!! warning "Během alarmu posádka ECLSS neopraví"
    Dokud běží poplach, posádka nemá přístup k ECLSS. Nežádej po ní opravu, dokud alarm neskončí.

Příkaz `tempres` v EM26 chyběl ve Stopařově průvodci (příloha E) a musel se posádce poslat v chatu.
