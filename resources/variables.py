# GoVendGo Monitoring — Variables
# Update SUPABASE_URL and SUPABASE_KEY via environment variables in CI

import os

# Supabase
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://tsnobtgthhyccyfjeabo.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")  # service role key, set in GitHub Secrets

# Truck
TRUCK_ID = "4ad56a60-79f7-4497-80c4-d996026534d6"

# GPS health threshold — alert if last ping is older than this many minutes
GPS_STALE_THRESHOLD_MINUTES = 10

# Menu
MIN_MENU_ITEMS = 3
MIN_ITEM_PRICE = 0.01  # anything at or below this is suspicious

# GoVendGo production URL
BASE_URL = os.getenv("BASE_URL", "https://govendgo.com")
WEBHOOK_URL = f"{BASE_URL}/api/webhooks/square"
