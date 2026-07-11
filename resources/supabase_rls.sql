-- RLS policies for the monitoring tables.
-- Run AFTER supabase_schema.sql (tables must exist).
--
-- Goal: let the monitoring suite run with a publishable (anon) key
-- instead of the service role key. The suite needs:
--   INSERT on test_runs          (listener writes results)
--   INSERT on monitoring_events  (checkout flow suite)
--   SELECT on truck_locations    (GPS health — frontend already reads this)
--   SELECT on menu_items         (menu health — frontend already reads this)
--
-- NOTE: do NOT enable RLS on truck_locations / menu_items here.
-- The frontend depends on them; verify their existing policies in the
-- dashboard (Authentication -> Policies) before touching them.

-- test_runs: allow anonymous inserts, no reads/updates/deletes
alter table test_runs enable row level security;

drop policy if exists "monitoring can insert test results" on test_runs;
create policy "monitoring can insert test results"
  on test_runs
  for insert
  to anon
  with check (true);

-- monitoring_events: allow anonymous inserts, no reads/updates/deletes
alter table monitoring_events enable row level security;

drop policy if exists "monitoring can insert events" on monitoring_events;
create policy "monitoring can insert events"
  on monitoring_events
  for insert
  to anon
  with check (true);
