# OfficeHours — SEN Group 5

A Flask-based professor office-hours scheduling platform. Students can create accounts, view available consultation slots, request appointments, and track booking decisions. Lecturers can publish availability and approve or decline requests.

## Features

- Student registration and sign-in
- Lecturer sign-in (lecturer accounts are created by an authorised administrator)
- Lecturer availability creation and management
- Student consultation requests with a topic
- Pending, approved, and declined booking states
- Role-protected routes, server-side validation, CSRF protection, and password hashing
- Responsive dark interface
- SQLite for local development and PostgreSQL support through `DATABASE_URL`

## 1. Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and set a unique `SECRET_KEY`. For local demo accounts and sample slots, keep `SEED_DEMO=true`. Do not enable demo seeding in production.

```bash
python run.py
```

Visit http://127.0.0.1:5000.

### Demo accounts

Available only when `SEED_DEMO=true`:

- Lecturer: `lecturer@demo.com` / `DemoPass123!`
- Student: `student@demo.com` / `DemoPass123!`

Change or remove demo credentials before any public demonstration. Never use these credentials for a real deployment.

## 2. Push the project to GitHub

Create an empty repository on GitHub (do not initialise it with a README, licence, or `.gitignore` if you already have this project folder). Then run these commands from the project root:

```bash
git init
git add .
git status
git commit -m "Initial commit: Professor Office Hours Scheduler"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your actual GitHub repository URL. If Git reports that `origin` already exists, use `git remote set-url origin YOUR-REPOSITORY-URL` instead.

### Important before pushing

- Do not add `.env`, database files, passwords, API keys, or other secrets to GitHub.
- `.gitignore` excludes these local files. Commit `.env.example` only; it contains placeholders.
- Check `git status` before committing. If `.env` was previously tracked, remove it from Git tracking with `git rm --cached .env` before committing.

## 3. Deploy from GitHub to Vercel

1. Sign in to Vercel and choose **Add New → Project**.
2. Import the GitHub repository.
3. Keep the project root directory as the repository root.
4. Add these environment variables in Vercel Project Settings:
   - `SECRET_KEY`: a long, random secret value
   - `DATABASE_URL`: connection string for a managed PostgreSQL database
   - `COOKIE_SECURE`: `true`
   - `SEED_DEMO`: `false` (or leave it unset)
5. Deploy.

The repository includes `api/index.py` and `vercel.json` for the Vercel Python function entry point.

### Database note

SQLite is for local development only. Vercel's serverless filesystem is not a reliable persistent database. Use managed PostgreSQL for deployed users and bookings. Configure the database provider to allow connections from your deployment and use its recommended pooled connection URL where applicable.

## 4. Lecturer accounts

Public registration intentionally creates student accounts only. Create lecturer accounts through a trusted administrative process or the included `scripts/create_lecturer.py` script. Do not expose an unrestricted public lecturer-registration route.

## Project structure

```text
app/
  __init__.py
  models.py
  auth.py
  main.py
  student.py
  lecturer.py
  seed.py
  templates/
  static/
api/index.py
scripts/create_lecturer.py
.github/workflows/python-check.yml
run.py
vercel.json
requirements.txt
.env.example
```

## Booking policy and production considerations

Requests begin as `pending`. A lecturer can approve one request per slot or decline a request. The backend checks for an existing approved request before approval. For production workloads with concurrent approvals, add a database-level unique partial index in PostgreSQL:

```sql
CREATE UNIQUE INDEX one_approved_booking_per_slot
ON bookings (slot_id)
WHERE status = 'approved';
```

Review and test the implementation, database configuration, timezone assumptions, and deployment settings before using it for real academic scheduling.
# Scheduler
