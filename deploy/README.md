# Deploy Man of Steel ERP (one server, one command)

Runs everything on one Linux server with Docker: **MySQL**, the **API**, the **website**, and **Caddy** for automatic HTTPS.
Only ports 80 and 443 are open; the database and API are private.

## 1. What you need

- A Linux server (Ubuntu 24.04, **2 GB RAM** or more), e.g. DigitalOcean, Hetzner, AWS Lightsail (Mumbai region).
- A domain or subdomain (e.g. `erp.yourgym.in`) with a DNS **A record** pointing to the server's IP.

## 2. First-time setup (on the server)

```bash
curl -fsSL https://get.docker.com | sh
git clone https://github.com/1Goutham/ManofsteelERP.git /opt/erp
cd /opt/erp/deploy
cp .env.example .env
nano .env        # set DOMAIN, and paste a different `openssl rand -base64 36` into each secret
docker compose up -d --build
```

The first build takes 3–5 minutes. When the API starts it creates the tables and loads the plans by itself.

Create your login (do this once):

```bash
docker compose exec api python -m app.cli create-owner --email you@yourgym.in --name "Your Name"
```

Open `https://erp.yourgym.in` and log in.

## 3. Updating to a new version

```bash
cd /opt/erp && git pull && cd deploy && docker compose up -d --build
```

## 4. Backups (do this!)

Back up the database every night at 2 am and keep 14 days:

```bash
mkdir -p /opt/erp/deploy/backups
(crontab -l 2>/dev/null; echo '0 2 * * * cd /opt/erp/deploy && docker compose exec -T mysql sh -c "mysqldump -uaathlytx -p\$MYSQL_PASSWORD --single-transaction --no-tablespaces aathlytx" | gzip > backups/erp-$(date +\%F).sql.gz && find backups -name "*.sql.gz" -mtime +14 -delete') | crontab -
```

Copy the `backups/` folder off the server now and then (Google Drive, your laptop).

Restore a backup:

```bash
gunzip -c backups/erp-2026-01-31.sql.gz | docker compose exec -T mysql sh -c 'mysql -uaathlytx -p$MYSQL_PASSWORD aathlytx'
```

## 5. Useful commands (inside `/opt/erp/deploy`)

| Command | Does |
| --- | --- |
| `docker compose ps` | Is everything running? |
| `docker compose logs -f api` | API log (use `web`, `caddy` or `mysql` for the others) |
| `docker compose restart` | Restart everything |
| `docker compose exec api python -m app.cli daily` | Run the daily jobs now |

## Notes

- **Keep `deploy/.env` safe** and never commit it. If you lose `DB_PASSWORD` you can't reach the database.
- If the site shows a certificate error, the DNS record isn't pointing at this server yet. Fix it and run `docker compose restart caddy`.
- Biometric terminals (later) can push to `https://your-domain/iclock/...`. The website forwards them to the API.
