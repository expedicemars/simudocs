# Discord bot – technická podpora expedice

Bot odpovídá na Discordu na technické dotazy k simulované expedici (síť, servery,
Rover, Grafana, skafandry, datasheety…). Než odpoví, sám si dohledá podklady
v tomto git repozitáři a uvede, odkud informace má.

Odpovídá **lokální jazykový model přes [Ollamu](https://ollama.com)**. Neplatí se
za něj nic a funguje i bez internetu. K Discordu se ale bot připojit musí.
Volitelně umí místo něj použít Claude přes placené Anthropic API
(viz [Claude místo lokálního modelu](#claude-místo-lokálního-modelu)).

- Čte **jen soubory, které jsou v gitu** (`git ls-files`). K souborům z `.gitignore`
  (`wifi_local.h`, `audit/` …) se nedostane.
- Repozitář si každých 10 minut sám aktualizuje (`git pull --ff-only`).
- Na nový dotaz založí vlákno. Ve vlákně se dá navazovat bez @zmínky
  (nejvýš 10 dotazů na jedno vlákno, pak je třeba začít nové).
- Lokální model zpracovává dotazy po jednom, další čekají ve frontě.

## Model a hardware

Výchozí model je **`qwen3.5:35b-a3b`** (22 GB, MoE: z 35 miliard parametrů počítá
při každém kroku jen 3 miliardy). Na notebooku s RTX 3060 (6 GB) a 64 GB RAM běží
většinou z RAM. Odpověď trvá zhruba **20 s až 3 min** podle toho, kolik toho musí
dohledat. První dotaz po startu trvá déle, protože se model načítá do paměti.

- **Přemýšlení (`OLLAMA_THINK`) nechte zapnuté.** Bez něj model nedohledává
  v dokumentaci a odpovídá obecně z hlavy, často špatně.
- Rychlejší, ale slabší varianta: `OLLAMA_MODEL=qwen3.5:4b`. Celý se vejde do grafiky,
  jenže hůř hledá a hůř píše česky.

Model stáhneš takhle:

```bash
ollama pull qwen3.5:35b-a3b
```

## Discord aplikace

1. <https://discord.com/developers/applications> → **New Application**.
2. **Bot** → **Reset Token**, token si ulož. Zapni **Message Content Intent**.
3. **OAuth2 → URL Generator**: scope `bot`, oprávnění *View Channels, Send Messages,
   Create Public Threads, Send Messages in Threads, Read Message History*.
   Vygenerovaným odkazem pozvi bota na server.

## Spuštění

```bash
cd discord-bot
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Soubor `discord-bot/.env` (v gitu se ignoruje, `chmod 600 .env`):

```bash
DISCORD_TOKEN=...
# volitelné:
# OLLAMA_MODEL=qwen3.5:35b-a3b
# OLLAMA_HOST=http://localhost:11434       # Ollama na jiném stroji: http://10.20.0.x:11434
# OLLAMA_NUM_CTX=32768                     # velikost kontextu; méně = rychlejší, ale může nestačit
# ALLOWED_CHANNEL_IDS=123456789012345678   # kanály, kde bot odpovídá i bez @zmínky
# GIT_PULL_INTERVAL=600                    # 0 = repo neaktualizovat (na vývojovém PC nastav 0)
```

Spuštění:

```bash
set -a; . ./.env; set +a; .venv/bin/python bot.py
```

V logu uvidíš `Přihlášen jako …`. V Discordu pak napiš `@SimuBot rover nejede,
Grafana ho ukazuje offline`. Bot založí vlákno, dohledá postup v `docs/co-delat-kdyz/`
a odpoví. V logu je vidět, které soubory model hledal a četl.

### Jako služba (systemd)

`/etc/systemd/system/simubot.service`:

```ini
[Unit]
Description=SimuDocs Discord bot
After=network-online.target ollama.service
Wants=network-online.target

[Service]
User=simubot
WorkingDirectory=/opt/simudocs/discord-bot
EnvironmentFile=/opt/simudocs/discord-bot/.env
ExecStart=/opt/simudocs/discord-bot/.venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo useradd -r -s /usr/sbin/nologin simubot
sudo chown -R simubot: /opt/simudocs
sudo systemctl daemon-reload
sudo systemctl enable --now simubot
journalctl -u simubot -f
```

## Claude místo lokálního modelu

Do `.env` přidej:

```bash
LLM_BACKEND=claude
ANTHROPIC_API_KEY=sk-ant-...
# CLAUDE_MODEL=claude-sonnet-5-5
```

Claude odpovídá rychleji a lépe, ale potřebuje internet a platí se za spotřebu.
Předplatné Claude Pro/Max API nezahrnuje, klíč a kredit se zakládají na
<https://console.anthropic.com>. Jeden dotaz vyjde zhruba na 0,02–0,15 $.

## Když něco nejde

| Příznak | Co zkontrolovat |
|---|---|
| Bot je na Discordu offline | `systemctl status simubot`, `journalctl -u simubot`; špatný `DISCORD_TOKEN` |
| Bot je online, ale nereaguje | Je zapnutý **Message Content Intent**? Má bot v kanálu oprávnění? |
| „Nedostanu se k lokálnímu modelu“ | `systemctl status ollama`, `ollama list` |
| „Lokální model hlásí chybu … not found“ | Model není stažený: `ollama pull <model>` |
| Odpovídá hrozně pomalu | `ollama ps` ukáže, kolik modelu je na GPU. Zkus menší `OLLAMA_NUM_CTX` nebo menší model |
| Odpovídá obecně, bez odkazů na soubory | Nevypnul někdo `OLLAMA_THINK`? Případně je model příliš malý |
| Odpovídá podle staré dokumentace | `git pull` v repu (v logu hledej `git pull selhal`) |
