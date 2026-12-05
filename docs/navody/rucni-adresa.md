# Jak dát počítači adresu ručně

Když v síti nefunguje router (OPNsense), počítač nedostane adresu sám. Proxmox má ale pevnou adresu `10.20.0.2`, takže se k němu dostaneš, když si adresu nastavíš ručně.

## Nastavení (Windows 10/11)

1. Stiskni **Windows**, napiš `ncpa.cpl` a stiskni **Enter**. Otevře se seznam síťových připojení.
2. Pravým tlačítkem klikni na připojení, kterým jsi v síti (**Ethernet** nebo **Wi-Fi**) → **Vlastnosti**.
3. Vyber **Protokol IP verze 4 (TCP/IPv4)** → **Vlastnosti**.
4. Zaškrtni **Použít následující adresu IP** a vyplň:
    - Adresa IP: `10.20.0.250`
    - Maska podsítě: `255.255.255.0`
    - Výchozí brána: `10.20.0.1`
5. Dole zaškrtni **Použít následující adresy serverů DNS**: `10.20.0.16`
6. **OK** → **OK**.

!!! warning "Po opravě to vrať"
    Až síť zase funguje, vrať v tomtéž okně **Získat adresu IP ze serveru DHCP automaticky** a **Získat adresu serveru DNS automaticky**. Jinak by se mohla adresa `10.20.0.250` potkat s jiným zařízením.
