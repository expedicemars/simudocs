# Kamery – živý obraz (Langara)

Konfigurace webu <http://10.20.0.11:8090>, který ukazuje dvě kamery a umí přepínat kvalitu.
Na Langaře leží v `/root/kamery`. Popis: `docs/infrastruktura/debian-app.md`, část *Kamery – živý obraz*.

| Soubor | Co dělá |
|---|---|
| `docker-compose.yml` | dva kontejnery: `go2rtc` (video z kamer) a `web` (nginx, port 8090) |
| `go2rtc.yaml` | adresy streamů kamer (obě kamery video1–3: HD, SD, nízká) |
| `nginx.conf` | stránka + propouští ven jen video (`/api/ws`), ne seznam kamer s hesly |
| `web/index.html` | stránka se dvěma kamerami a přepínačem kvality; seznam kamer a kvalit je v proměnné `CAMS` |
| `.env.example` | šablona přihlášení ke kamerám |

## Postavení od nuly

```bash
scp -r konfigurace/langara/kamery root@10.20.0.11:/root/
ssh root@10.20.0.11
cd /root/kamery
cp .env.example .env && nano .env      # doplň CAM_PASS
chmod 600 .env
docker compose up -d
```

Pak otevři <http://10.20.0.11:8090>.

## Změna kamery nebo hesla

- Jiná adresa kamery: uprav `go2rtc.yaml` a spusť `docker compose restart go2rtc`.
- Jiné heslo: uprav `.env` a spusť `docker compose up -d --force-recreate go2rtc`.
