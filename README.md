# GoVendGo Monitoring

Automated health monitoring for the [GoVendGo](https://govendgo.com) platform — a real-time GPS tracking and mobile ordering service for food trucks. Built with Robot Framework and run on a GitHub Actions schedule, it continuously verifies that live production data (GPS pings from an LTE tracker, menu data, checkout events) looks healthy, and logs every result back to Supabase for trend analysis.

## How the automation works

A GitHub Actions workflow (`.github/workflows/monitor.yml`) runs the full Robot Framework suite:

- **Every 30 minutes** via cron (actual runs drift to ~60–90 min on shared runners)
- **On demand** via the "Run workflow" button in the Actions tab

Each run installs dependencies, executes all suites in `tests/` against the live Supabase project, uploads the Robot output (`log.html`, `report.html`, `output.xml`) as a build artifact, and — through a custom listener (`listeners/result_writer.py`) — writes one row per test to a `test_runs` table in Supabase with the test name, status, duration, and failure message.

The scheduled runs double as a keep-alive: each one queries the database, which prevents Supabase free-tier auto-pausing.

## What it tests

**GPS health (`tests/gps_health.robot`)** — verifies the truck's LTE GPS tracker (LILYGO T-SIM7600G) is posting location pings:

- *GPS Ping Is Recent* — fails if the newest ping in `truck_locations` is older than 15 minutes (the tracker posts every 5 minutes while powered). This check is **operating-hours aware**: outside 6 AM–6 PM Pacific it is skipped rather than failed, since the tracker is expected to be powered off overnight. A 30-minute grace window after opening avoids false alarms while the tracker boots and acquires a fix.
- *GPS Record Has Required Fields* — confirms the latest ping has `latitude`, `longitude`, and `recorded_at`.

**Menu health (`tests/menu_items.robot`)** — validates live menu data:

- Minimum number of available items
- No suspicious prices (catches leftover test data)
- Menu endpoint returns a non-empty response

**Checkout flow (`tests/checkout_flow.robot`)** — writes synthetic checkout-funnel events (`checkout_started`, `payment_step_reached`) to a `monitoring_events` table for dashboarding.

Thresholds, operating hours, and truck configuration live in `resources/variables.py`. The Supabase REST keywords live in `resources/supabase_keywords.py`.

## Project layout

```
.github/workflows/monitor.yml   CI schedule + steps
tests/                          Robot Framework suites
resources/                      Python keywords, config, Supabase schema
listeners/result_writer.py      Writes each test result to Supabase
results/                        Generated Robot output (gitignored)
```

## Running locally

Requires Python 3.9+ (for `zoneinfo`).

```bash
# One-time setup
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Credentials — create .env (gitignored), then load it
cat > .env <<'EOF'
export SUPABASE_URL="https://<your-project>.supabase.co"
export SUPABASE_KEY="<your-key>"
export BASE_URL="https://govendgo.com"
EOF
source .env

# Full suite, same as CI (logs results to Supabase)
robot --listener listeners/result_writer.py --outputdir results tests/

# Without Supabase result logging
robot --outputdir results tests/

# Single suite or single test
robot --outputdir results tests/gps_health.robot
robot --outputdir results --test "GPS Ping Is Recent" tests/

# View results
open results/report.html
```

On subsequent sessions: `source .venv/bin/activate && source .env`.

## Supabase setup

Run `resources/supabase_schema.sql` in the Supabase SQL editor. It creates the `test_runs` and `monitoring_events` tables (idempotent), plus a `monitoring_daily_summary` view for charting pass/fail trends.

## CI configuration

`SUPABASE_URL`, `SUPABASE_KEY`, and `BASE_URL` are stored as GitHub **repository secrets** (Settings → Secrets and variables → Actions). The workflow has read-only permissions.

## Notes

- Never commit `.env` or `results/` — Robot logs can embed credentials from the environment.
- A red *GPS Ping Is Recent* during operating hours means the tracker has genuinely stopped posting — check device power and cellular registration.
- Skipped (yellow) GPS checks outside operating hours are expected and keep the workflow green overnight.
