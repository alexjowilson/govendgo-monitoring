-- Create the table used by the Robot listener for suite results.
create table if not exists test_runs (
  id uuid primary key default gen_random_uuid(),
  run_at timestamptz default now(),
  test_name text not null,
  status text not null,
  duration_ms int default 0,
  message text default ''
);

-- Create a second table for custom workflow events such as
-- add_to_cart, checkout_started, payment_success, etc.
create table if not exists monitoring_events (
  id uuid primary key default gen_random_uuid(),
  event_name text not null,
  status text not null,
  details jsonb default '{}'::jsonb,
  occurred_at timestamptz default now()
);

create index if not exists idx_test_runs_run_at on test_runs(run_at desc);
create index if not exists idx_monitoring_events_name on monitoring_events(event_name);
create index if not exists idx_monitoring_events_occurred_at on monitoring_events(occurred_at desc);

-- Handy summary for charts in Grafana / Supabase charts.
create or replace view monitoring_daily_summary as
select
  date_trunc('day', run_at) as day,
  test_name,
  status,
  count(*) as run_count
from test_runs
group by 1, 2, 3
order by 1, 2, 3;
