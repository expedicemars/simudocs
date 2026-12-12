"""Discord bot, který odpovídá na technické dotazy k simulované expedici.

Odpovídá jazykový model, který si sám dohledává podklady v tomto git repozitáři.
Výchozí je lokální model přes Ollamu (běží i bez internetu), volitelně
Claude přes Anthropic API (LLM_BACKEND=claude).

K repozitáři má přístup jen pro čtení, a to pouze k souborům, které jsou v gitu
(git ls-files), takže se nikdy nedostane k ničemu z .gitignore (wifi_local.h, audit/ …).

Spuštění: viz README.md v této složce.
"""

from __future__ import annotations

import asyncio
import logging
import os
import re
from pathlib import Path

import discord

log = logging.getLogger("simubot")

# --- konfigurace z prostředí -------------------------------------------------

DISCORD_TOKEN = os.environ.get("DISCORD_TOKEN", "")
REPO_DIR = Path(os.environ.get("REPO_DIR", Path(__file__).resolve().parent.parent)).resolve()
LLM_BACKEND = os.environ.get("LLM_BACKEND", "ollama").lower()  # ollama | claude

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen3.5:35b-a3b")
OLLAMA_NUM_CTX = int(os.environ.get("OLLAMA_NUM_CTX", "32768"))
OLLAMA_THINK = os.environ.get("OLLAMA_THINK", "true").lower() in {"1", "true", "yes", "ano"}

CLAUDE_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
CLAUDE_EFFORT = os.environ.get("CLAUDE_EFFORT", "medium")

# Kanály, kde bot reaguje i bez @zmínky (čárkou oddělená ID). Prázdné = jen na @zmínku.
ALLOWED_CHANNEL_IDS = {int(x) for x in os.environ.get("ALLOWED_CHANNEL_IDS", "").split(",") if x.strip()}
# Jak často stáhnout novou verzi repa (sekundy). 0 = nikdy.
GIT_PULL_INTERVAL = int(os.environ.get("GIT_PULL_INTERVAL", "600"))
MAX_TOOL_ROUNDS = int(os.environ.get("MAX_TOOL_ROUNDS", "12"))
MAX_QUESTIONS_PER_THREAD = int(os.environ.get("MAX_QUESTIONS_PER_THREAD", "10"))
HISTORY_TURNS = 4  # kolik předchozích otázek a odpovědí z vlákna model vidí

# Lokální model má menší kontext, tak mu posíláme kratší výsledky nástrojů.
MAX_TOOL_OUTPUT = int(os.environ.get("MAX_TOOL_OUTPUT", "12000" if LLM_BACKEND == "ollama" else "30000"))
TEXT_SUFFIXES = {
    ".md", ".txt", ".py", ".go", ".ino", ".h", ".c", ".cpp", ".json", ".yaml", ".yml",
    ".sh", ".html", ".css", ".js", ".toml", ".ini", ".cfg", ".conf", ".mod", ".sum", ".csv",
}

SYSTEM_PROMPT = """\
Jsi technická podpora simulované expedice na Mars. Ptají se tě správci, letové \
řízení a členové posádky na Discordu. Odpovídáš vždy česky.

Máš přístup jen pro čtení ke git repozitáři SimuDocs, kde je veškerá technická \
dokumentace: ostrovní síť (Proxmox, OPNsense, Centauri/AD+DNS, Langara/aplikační \
server, Helios/Grafana, MQTT broker 10.20.0.11), rozhodovací strom „Co dělat, když…“ \
v docs/co-delat-kdyz/, experimenty (Rover, Zavlažování, ovladač, firmware ESP32), \
konfigurace serverů a datasheety součástek (PDF).

Jak pracovat:
- Než odpovíš, dohledej to v repozitáři nástroji search, list_files a read_file. \
Neodpovídej z hlavy, pokud jde o konkrétní adresy, piny, postupy nebo názvy strojů.
- Když dotaz popisuje problém, projdi příslušnou větev v docs/co-delat-kdyz/ a veď \
tazatele krok po kroku tak, jak to popisuje dokumentace.
- U každého faktu uveď, odkud je (cesta k souboru). Pro soubory ve složce docs/ dej \
odkaz na web: z docs/co-delat-kdyz/rover.md je \
https://expedicemars.github.io/simudocs/co-delat-kdyz/rover/ (bez „docs/“ a bez „.md“).
- Když dokumentace odpověď neobsahuje, řekni to rovnou a doporuč kontaktovat správce \
(docs/co-delat-kdyz/eskalace.md). Nic si nevymýšlej.
- Hesla v repozitáři nejsou a nikdy je neuváděj ani neodhaduj; řekni jen, kde je najít, \
pokud to dokumentace uvádí.
- Píšeš do Discordu: stručně, věcně, krátké odstavce a odrážky, příkazy v blocích kódu. \
Žádné tabulky (Discord je nevykreslí). Odpověď drž pod 1500 znaků, pokud to jde.
"""

TOOL_SPECS = [
    {
        "name": "list_files",
        "description": (
            "Vypíše soubory v repozitáři SimuDocs (jen soubory v gitu). "
            "Volitelně jen pod danou složkou, např. 'docs/co-delat-kdyz'."
        ),
        "schema": {
            "type": "object",
            "properties": {
                "prefix": {"type": "string", "description": "Složka nebo začátek cesty. Prázdné = celé repo."},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "search",
        "description": (
            "Fulltextové hledání v textových souborech repozitáře (git grep, bez ohledu na velikost písmen). "
            "Vrací cestu, číslo řádku a řádek. Pattern je rozšířený regulární výraz (ERE). "
            "PDF datasheety se neprohledávají – na ty použij read_file."
        ),
        "schema": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Hledaný text nebo regulární výraz."},
                "prefix": {"type": "string", "description": "Omezit na složku, např. 'experimenty'."},
            },
            "required": ["pattern"],
            "additionalProperties": False,
        },
    },
    {
        "name": "read_file",
        "description": (
            "Přečte soubor z repozitáře. Textové soubory po řádcích (start_line, max_lines), "
            "PDF po stránkách (start_line = první stránka, max_lines = počet stránek)."
        ),
        "schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Cesta k souboru relativně ke kořeni repa."},
                "start_line": {"type": "integer", "description": "Od kterého řádku/stránky (od 1). Výchozí 1."},
                "max_lines": {"type": "integer", "description": "Kolik řádků (výchozí 200) / stránek PDF (výchozí 3)."},
            },
            "required": ["path"],
            "additionalProperties": False,
        },
    },
]


class UserFacingError(Exception):
    """Chyba, jejíž text se pošle do Discordu."""


# --- přístup k repozitáři ----------------------------------------------------

async def run_git(*args: str) -> str:
    proc = await asyncio.create_subprocess_exec(
        "git", "-C", str(REPO_DIR), *args,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
    )
    out, err = await proc.communicate()
    if proc.returncode not in (0, 1):  # git grep vrací 1, když nic nenajde
        raise RuntimeError(err.decode(errors="replace").strip() or f"git {args[0]} selhal")
    return out.decode(errors="replace")


async def tracked_files() -> list[str]:
    return [f for f in (await run_git("ls-files")).splitlines() if f]


def clip(text: str) -> str:
    if len(text) <= MAX_TOOL_OUTPUT:
        return text
    return text[:MAX_TOOL_OUTPUT] + "\n… (zkráceno, upřesni dotaz nebo čti po částech)"


def norm_path(p: str) -> str:
    p = p.strip()
    while p.startswith("./"):
        p = p[2:]
    return p.lstrip("/")


async def tool_list_files(prefix: str = "") -> str:
    prefix = norm_path(prefix)
    files = [f for f in await tracked_files() if f.startswith(prefix)]
    return clip("\n".join(files)) if files else f"Pod '{prefix}' nejsou žádné soubory."


async def tool_search(pattern: str, prefix: str = "") -> str:
    args = ["grep", "-n", "-I", "-i", "-E", "--max-count=20", "-e", pattern, "--"]
    args.append(norm_path(prefix) or ".")
    args.append(":(exclude)docs/assets/js/*")  # přibalený mermaid.min.js
    out = await run_git(*args)
    if not out.strip():
        return "Nic nenalezeno. Zkus jiné slovo, kratší výraz nebo list_files."
    lines = [ln if len(ln) <= 300 else ln[:300] + "…" for ln in out.splitlines()]
    return clip("\n".join(lines))


async def tool_read_file(path: str, start_line: int = 1, max_lines: int | None = None) -> str:
    path = norm_path(path)
    if path not in set(await tracked_files()):
        return f"Soubor '{path}' v repozitáři není (nebo není v gitu). Použij list_files."
    full = (REPO_DIR / path).resolve()
    if REPO_DIR not in full.parents:
        return "Neplatná cesta."
    start = max(1, start_line)

    if full.suffix.lower() == ".pdf":
        return await asyncio.to_thread(read_pdf, full, start, max_lines or 3)
    if full.suffix.lower() not in TEXT_SUFFIXES and full.name not in {"Makefile", ".gitignore"}:
        return f"'{path}' je binární soubor ({full.suffix}), ten číst neumím."

    lines = full.read_text(errors="replace").splitlines()
    count = max_lines or 200
    chunk = lines[start - 1:start - 1 + count]
    body = "\n".join(f"{start + i}: {ln}" for i, ln in enumerate(chunk))
    rest = len(lines) - (start - 1 + len(chunk))
    if rest > 0:
        body += f"\n… dalších {rest} řádků (pokračuj start_line={start + len(chunk)})"
    return clip(body)


def read_pdf(full: Path, first_page: int, pages: int) -> str:
    from pypdf import PdfReader

    reader = PdfReader(full)
    total = len(reader.pages)
    last = min(total, first_page - 1 + pages)
    parts = [f"[{full.name}: stránky {first_page}–{last} z {total}]"]
    for i in range(first_page - 1, last):
        parts.append(f"--- strana {i + 1} ---\n{reader.pages[i].extract_text() or ''}")
    return clip("\n".join(parts))


async def run_tool(name: str, args: dict) -> tuple[str, bool]:
    """Vrátí (výsledek, je_chyba)."""
    try:
        if name == "list_files":
            return await tool_list_files(str(args.get("prefix") or "")), False
        if name == "search":
            if not isinstance(args.get("pattern"), str) or not args["pattern"]:
                return "Chybí parametr 'pattern'.", True
            return await tool_search(args["pattern"], str(args.get("prefix") or "")), False
        if name == "read_file":
            if not isinstance(args.get("path"), str):
                return "Chybí parametr 'path'.", True
            start = int(args.get("start_line") or 1)
            count = int(args["max_lines"]) if args.get("max_lines") else None
            return await tool_read_file(args["path"], start, count), False
        return f"Neznámý nástroj {name}.", True
    except Exception as e:  # chybu vrátíme modelu, ať to zkusí jinak
        log.warning("nástroj %s selhal: %s", name, e)
        return f"Chyba: {e}", True


# --- lokální model (Ollama) --------------------------------------------------

_ollama = None
# Lokální model zvládne rozumně jen jeden dotaz naráz, další počkají ve frontě.
_ollama_slot = asyncio.Semaphore(1)
FINAL_NUDGE = "Hledání už stačilo. Teď odpověz tazateli z toho, co jsi zjistil(a), bez dalšího volání nástrojů."


async def ask_ollama(messages: list[dict]) -> str:
    global _ollama
    import ollama
    import httpx

    if _ollama is None:
        _ollama = ollama.AsyncClient(host=OLLAMA_HOST)
    tools = [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                                "parameters": t["schema"]}} for t in TOOL_SPECS]
    msgs: list = [{"role": "system", "content": SYSTEM_PROMPT}, *messages]

    async with _ollama_slot:
        for round_no in range(MAX_TOOL_ROUNDS + 1):
            last = round_no == MAX_TOOL_ROUNDS
            if last:
                msgs.append({"role": "user", "content": FINAL_NUDGE})
            try:
                resp = await _ollama.chat(
                    model=OLLAMA_MODEL,
                    messages=msgs,
                    tools=None if last else tools,
                    think=OLLAMA_THINK,
                    options={"num_ctx": OLLAMA_NUM_CTX},
                    keep_alive="30m",
                )
            except (httpx.ConnectError, ConnectionError) as e:
                raise UserFacingError("Nedostanu se k lokálnímu modelu (běží Ollama?). Dej vědět správci bota.") from e
            except ollama.ResponseError as e:
                log.error("Ollama: %s", e)
                raise UserFacingError(f"Lokální model hlásí chybu: {e.error}") from e

            msg = resp.message
            log.info("ollama kolo %d: prompt=%s out=%s nástroje=%d", round_no, resp.prompt_eval_count,
                     resp.eval_count, len(msg.tool_calls or []))
            msgs.append(msg)
            if not msg.tool_calls:
                return (msg.content or "").strip() or "(prázdná odpověď)"

            for call in msg.tool_calls:
                args = dict(call.function.arguments or {})
                out, _ = await run_tool(call.function.name, args)
                log.info("nástroj %s %s -> %d znaků", call.function.name, args, len(out))
                msgs.append({"role": "tool", "content": out, "tool_name": call.function.name})

    return "Hledání trvalo moc dlouho, zkus otázku zúžit."


# --- Claude přes Anthropic API ----------------------------------------------

_claude = None


async def ask_claude(messages: list[dict]) -> str:
    global _claude
    import anthropic

    if _claude is None:
        _claude = anthropic.AsyncAnthropic()
    tools = [{"name": t["name"], "description": t["description"], "input_schema": t["schema"]} for t in TOOL_SPECS]
    history = list(messages)

    for _ in range(MAX_TOOL_ROUNDS):
        try:
            response = await _claude.beta.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=16000,
                system=SYSTEM_PROMPT,
                tools=tools,
                messages=history,
                output_config={"effort": CLAUDE_EFFORT},
                cache_control={"type": "ephemeral"},
                # Když bezpečnostní filtr dotaz odmítne, API ho samo zkusí na záložním modelu.
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
        except anthropic.RateLimitError as e:
            raise UserFacingError("Teď je moc dotazů najednou, zkus to prosím za chvíli.") from e
        except anthropic.APIConnectionError as e:
            raise UserFacingError("Nedostanu se k Claude API (není internet?).") from e
        except anthropic.APIStatusError as e:
            log.exception("API chyba")
            raise UserFacingError(f"Chyba API ({e.status_code}). Dej vědět správci bota.") from e

        history.append({"role": "assistant", "content": response.content})
        log.info("stop=%s in=%s cache_read=%s out=%s", response.stop_reason, response.usage.input_tokens,
                 response.usage.cache_read_input_tokens, response.usage.output_tokens)

        if response.stop_reason == "refusal":
            return "Na tohle odpovědět nemůžu. Zkus dotaz formulovat jinak, nebo kontaktuj správce."
        if response.stop_reason != "tool_use":
            text = "\n".join(b.text for b in response.content if b.type == "text").strip()
            if response.stop_reason == "max_tokens":
                text += "\n\n(odpověď byla useknutá)"
            return text or "(prázdná odpověď)"

        results = []
        for block in response.content:
            if block.type == "tool_use":
                out, is_err = await run_tool(block.name, block.input if isinstance(block.input, dict) else {})
                log.info("nástroj %s %s -> %d znaků", block.name, block.input, len(out))
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": out, "is_error": is_err})
        history.append({"role": "user", "content": results})

    return "Hledání trvalo moc dlouho, zkus otázku zúžit."


async def answer(turns: list[tuple[str, str]], question: str) -> str:
    """Odpověď na otázku; `turns` jsou předchozí (otázka, odpověď) z téhož vlákna."""
    messages: list[dict] = []
    for q, a in turns[-HISTORY_TURNS:]:
        messages += [{"role": "user", "content": q}, {"role": "assistant", "content": a}]
    messages.append({"role": "user", "content": question})
    if LLM_BACKEND == "claude":
        return await ask_claude(messages)
    return await ask_ollama(messages)


# --- Discord -----------------------------------------------------------------

intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)

# Historie pro každé vlákno, které bot založil (jen v paměti).
threads: dict[int, dict] = {}


def split_message(text: str, limit: int = 1900) -> list[str]:
    chunks: list[str] = []
    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)
        if cut < limit // 2:
            cut = limit
        chunks.append(text[:cut])
        text = text[cut:].lstrip("\n")
    if text:
        chunks.append(text)
    return chunks


def clean_question(message: discord.Message) -> str:
    text = message.content
    if bot.user:
        text = re.sub(rf"<@!?{bot.user.id}>", "", text)
    return text.strip()


@bot.event
async def on_ready():
    model = CLAUDE_MODEL if LLM_BACKEND == "claude" else f"{OLLAMA_MODEL} @ {OLLAMA_HOST}"
    log.info("Přihlášen jako %s, repo %s, model %s", bot.user, REPO_DIR, model)


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot or bot.user is None:
        return

    in_own_thread = isinstance(message.channel, discord.Thread) and message.channel.id in threads
    mentioned = bot.user in message.mentions
    in_allowed = message.channel.id in ALLOWED_CHANNEL_IDS
    is_dm = isinstance(message.channel, discord.DMChannel)
    if not (in_own_thread or mentioned or in_allowed or is_dm):
        return

    question = clean_question(message)
    if not question:
        return

    # Nový dotaz v kanálu -> založit vlákno, aby šlo navazovat a kanál zůstal přehledný.
    if in_own_thread:
        channel = message.channel
    elif isinstance(message.channel, discord.TextChannel):
        channel = await message.create_thread(name=question[:90] or "Dotaz", auto_archive_duration=1440)
    else:
        channel = message.channel  # DM nebo cizí vlákno

    state = threads.setdefault(channel.id, {"turns": [], "lock": asyncio.Lock()})
    async with state["lock"]:
        if len(state["turns"]) >= MAX_QUESTIONS_PER_THREAD:
            await channel.send("Tohle vlákno už je dlouhé – polož prosím další dotaz jako novou zprávu v kanálu.")
            return
        full_question = f"{message.author.display_name} se ptá: {question}"
        async with channel.typing():
            try:
                reply = await answer(state["turns"], full_question)
                state["turns"].append((full_question, reply))
            except UserFacingError as e:
                reply = str(e)
            except Exception:
                log.exception("neočekávaná chyba")
                reply = "Něco se pokazilo. Dej vědět správci bota."
        for chunk in split_message(reply):
            await channel.send(chunk)


async def pull_loop():
    if GIT_PULL_INTERVAL <= 0:
        return
    while True:
        try:
            await run_git("pull", "--ff-only", "--quiet")
        except Exception as e:
            log.warning("git pull selhal: %s", e)
        await asyncio.sleep(GIT_PULL_INTERVAL)


async def main():
    if not DISCORD_TOKEN:
        raise SystemExit("Chybí DISCORD_TOKEN (viz README.md).")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    async with bot:
        asyncio.create_task(pull_loop())
        await bot.start(DISCORD_TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
