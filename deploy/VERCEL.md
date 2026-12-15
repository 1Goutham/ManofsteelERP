# Deploy for free: Vercel + TiDB Cloud

You make **two Vercel projects from this one repo** (the API and the website) and one free database on **TiDB Cloud** (MySQL-compatible; Vercel has no MySQL).

```
Browser ──> Website (Vercel) ──> API (Vercel, FastAPI) ──> Database (TiDB Cloud)
```

> **Before you start: Vercel's free "Hobby" plan is for personal, non-commercial use.** A gym's business software counts as commercial use under Vercel's terms. It works on Hobby, but to stay within the rules, upgrade the account to **Pro** (about $20/month), or use the one-server Docker setup in [`README.md`](README.md). TiDB Cloud's free tier has no such limit.

Time needed: about 20 minutes. You need a GitHub login (Vercel and TiDB both let you sign in with it).

---

## Step 1: Create the database (TiDB Cloud)

1. Go to **tidbcloud.com** and sign up (free, no card needed).
2. Create a cluster: choose the **free** tier (called *Starter* or *Serverless*), cloud **AWS**, region **Singapore (ap-southeast-1)**. Name it `gym`.
3. When it is ready, click **Connect**:
   - Click **Generate Password** and **copy it now** (it is shown only once).
   - Note the **Host** (like `gateway01.ap-southeast-1.prod.aws.tidbcloud.com`), the **Port** (`4000`) and the **User** (like `4AbCdEf.root`).
4. Open **SQL Editor** in the left menu and run:
   ```sql
   CREATE DATABASE gym;
   ```
5. Build your **DATABASE_URL** from those values (one line, no spaces):
   ```
   mysql+pymysql://USER:PASSWORD@HOST:4000/gym?charset=utf8mb4
   ```
   If the password contains `@ : / ? # %`, generate a new one (letters and numbers only are easiest).

## Step 2: Deploy the API (Vercel project 1)

1. Go to **vercel.com** → **Add New… → Project** → import **ManofsteelERP** from GitHub.
2. **Project name:** `manofsteel-api`.
3. **Root Directory:** click **Edit** and choose **`backend`**. (Important!)
4. **Framework Preset:** FastAPI (or "Other" if FastAPI isn't listed).
5. Open **Environment Variables** and add these:

   | Name | Value |
   | --- | --- |
   | `ENVIRONMENT` | `production` |
   | `DATABASE_URL` | the URL from step 1.5 |
   | `DB_SSL` | `true` |
   | `DB_POOL_SIZE` | `2` |
   | `AUTO_SETUP` | `true` |
   | `ENABLE_SCHEDULER` | `false` |
   | `JWT_SECRET` | a long random text (see below) |
   | `CRON_SECRET` | another long random text |
   | `BIOMETRIC_WEBHOOK_SECRET` | another long random text |
   | `OWNER_EMAIL` | your login email, e.g. `you@yourgym.in` |
   | `OWNER_PASSWORD` | your login password (8+ characters) |
   | `OWNER_NAME` | your name |

   For each random text, use a password generator (e.g. 40 random letters and numbers). Use a different one for each.

6. Click **Deploy**. When it finishes, open `https://manofsteel-api.vercel.app/health` (use your project's real address, shown on the Vercel project page).
   You should see `{"ok":true,"env":"production"}`. The first visit sets up the database (tables, plans and your owner login), so it can take ~10 seconds.

## Step 3: Deploy the website (Vercel project 2)

1. In Vercel: **Add New… → Project** → import **ManofsteelERP** again.
2. **Project name:** `manofsteel` (this becomes `manofsteel.vercel.app`).
3. **Root Directory:** leave it as the repo root (`./`). **Framework:** Next.js.
4. **Environment Variables:**

   | Name | Value |
   | --- | --- |
   | `AATHLYTX_API_URL` | the API address from step 2.6, e.g. `https://manofsteel-api.vercel.app` (no `/` at the end) |

5. Click **Deploy**, open the website address and log in with `OWNER_EMAIL` / `OWNER_PASSWORD`.

**Done.** Each `git push` to `main` redeploys both projects automatically. Database changes in new versions are applied on their own (`AUTO_SETUP`).

---

## Good to know

- **Daily jobs** (renewal reminders, service-due alerts, churn scores) run once a day around 00:05–01:05 India time via **Vercel Cron**. You can see the runs under the API project → **Settings → Cron Jobs**.
- **Your own domain:** in the website project → **Settings → Domains**, add e.g. `erp.manofsteel.in` and follow the DNS instructions.
- **Changing your password later:** do it in the app. The `OWNER_*` variables are only used while there are no logins at all, so you can delete `OWNER_PASSWORD` from Vercel after the first login.
- **First load is slower:** after a quiet period the API "sleeps"; the first page then takes 1–3 seconds. That's normal on free hosting.
- **Backups:** TiDB Cloud's free tier keeps automatic daily backups. For your own copy, use **Export** in the TiDB console once a week.
- **Biometric terminals** (later) need the Docker setup: they push to a fixed server, which Vercel isn't.

## If something goes wrong

| What you see | Fix |
| --- | --- |
| `/health` shows an error or 500 | API project → **Logs**. Usually `DATABASE_URL` is wrong (check user, password, host, `/gym`) or `DB_SSL` isn't `true`. |
| Website says it can't reach the API | Check `AATHLYTX_API_URL` in the website project (https, no trailing `/`), then **Redeploy**. |
| Login says wrong password | `OWNER_*` only works on an empty database. If you changed it after the first start, the first value is the one that was saved. |
| Build fails on the API with a Python version error | API project → **Settings → Build & Deployment → Python version** → choose **3.12**. |
