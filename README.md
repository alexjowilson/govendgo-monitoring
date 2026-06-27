# GoVendGo Monitoring

This repository contains Robot Framework-based monitoring checks for the GoVendGo platform. It verifies GPS ping freshness and menu item data against live Supabase-backed data.

## What it checks

- GPS health: confirms the LILYGO device has posted a recent ping
- Menu health: confirms menu items exist and have reasonable prices

## Project layout

- `tests/` — Robot Framework test suites
- `resources/` — Python keywords and configuration
- `listeners/` — Robot listener that writes results to Supabase
- `results/` — generated Robot outputs

## Requirements

- Python 3.8+
- Robot Framework 7
- `requests`

Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Create a local `.env` file for your Supabase credentials. The file is already ignored by Git.

```bash
cat > .env <<'EOF'
export SUPABASE_URL="https://tsnobtgthhyccyfjeabo.supabase.co"
export SUPABASE_KEY="your_service_role_key"
export BASE_URL="https://govendgo.com"
EOF
```

Load it before running tests:

```bash
source .env
```

## Running tests

Run the full suite:

```bash
robot --pythonpath . --listener listeners/result_writer.py --outputdir results tests/
```

Run a single suite:

```bash
robot --pythonpath . --listener listeners/result_writer.py --outputdir results tests/gps_health.robot
```

## Supabase setup

If you want test result logging, create the `test_runs` table in Supabase:

```sql
create table test_runs (
  id uuid primary key default gen_random_uuid(),
  run_at timestamptz default now(),
  test_name text,
  status text,
  duration_ms int,
  message text
);
```

## Git workflow

Initialize and commit locally:

```bash
git init
git checkout -b main
git add README.md .gitignore requirements.txt listeners resources tests
git commit -m "Initial monitoring setup"
```

Add your remote and push:

```bash
git remote add origin https://github.com/your-username/your-repo.git
# or: git remote add origin https://gitlab.com/your-username/your-repo.git
git push -u origin main
```

If you already created a remote, use:

```bash
git push -u origin main
```

## Notes

- Keep your Supabase key in `.env` and never commit it.
- The GPS suite will fail if the device is offline or has not posted fresh data.
