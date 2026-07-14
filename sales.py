import requests
import csv
import os
import time
from datetime import datetime
from zoneinfo import ZoneInfo

channel_id = 'GWUEQXK8LL4US6XF'   # your write channel ID from the microbit code
read_api_key = 'T8D55CL2RDLGVFI5'  # <-- double check this is the READ key for THIS channel

item_fields = ['field1', 'field2', 'field3', 'field4']
item_names = ['milo', 'roti', 'aiskrim', 'Macaroni']

url = f'https://api.thingspeak.com/channels/{channel_id}/feeds/last.json'
params = {'api_key': read_api_key}

DATA_FILE = "sales_data.csv"
LAST_ENTRY_FILE = "last_entry.txt"  # stores only the last-processed entry's timestamp
LOCAL_TZ = ZoneInfo("Asia/Kuala_Lumpur")  # ThingSpeak timestamps come back in UTC


def load_last_seen_timestamp():
    """Read the timestamp of the last entry we actually processed, if any."""
    if os.path.exists(LAST_ENTRY_FILE):
        with open(LAST_ENTRY_FILE) as f:
            value = f.read().strip()
            return value if value else None
    return None


def save_last_seen_timestamp(timestamp):
    with open(LAST_ENTRY_FILE, "w") as f:
        f.write(timestamp)


def ensure_csv_header():
    """Create sales_data.csv with headers if it doesn't exist yet."""
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Day", "Item", "Sales"])


def load_all_rows():
    """Load the existing CSV into memory as {(date, item): {"Day":.., "Sales":..}}."""
    rows = {}
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, newline="") as f:
            reader = csv.DictReader(f)
            for r in reader:
                rows[(r["Date"], r["Item"])] = {
                    "Day": r["Day"],
                    "Sales": float(r["Sales"]),
                }
    return rows


def save_all_rows(rows):
    """Rewrite the whole CSV from the in-memory dict, sorted by date/item."""
    with open(DATA_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Day", "Item", "Sales"])
        for (d, item), info in sorted(rows.items()):
            writer.writerow([d, info["Day"], item, info["Sales"]])


def get_latest_entry():
    """
    Fetch ONLY the single latest entry ThingSpeak has -- not a sum,
    not a history, just whatever was written most recently.
    """
    response = requests.get(url, params=params)
    latest = response.json()

    if not isinstance(latest, dict):
        raise ValueError(
            f"Unexpected response from ThingSpeak (status {response.status_code}): "
            f"{response.text!r}"
        )
    return latest


def parse_entry(latest):
    """
    Pull out the entry's own timestamp (created_at) and its field values.
    We use the ENTRY's timestamp, not the script's current time, so the
    row gets logged under whatever day the microbit actually uploaded it.
    """
    created_at = latest.get("created_at")
    if not created_at:
        return None, None

    # ThingSpeak format looks like "2026-07-14T02:15:23Z" (UTC)
    entry_dt_utc = datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=ZoneInfo("UTC"))
    entry_dt_local = entry_dt_utc.astimezone(LOCAL_TZ)
    entry_date = entry_dt_local.date()

    readings = {}
    for name, field in zip(item_names, item_fields):
        value = latest.get(field)
        readings[name] = float(value) if value else 0.0

    return entry_date, readings


ensure_csv_header()
all_rows = load_all_rows()

print("Watching for the latest ThingSpeak entry... (checking every 60s)")

last_seen_timestamp = load_last_seen_timestamp()
if last_seen_timestamp:
    print(f"Resuming -- last processed entry was: {last_seen_timestamp}")

while True:
    try:
        latest = get_latest_entry()
        current_timestamp = latest.get("created_at")

        if current_timestamp is None:
            print("No entries on the channel yet.")
        elif current_timestamp == last_seen_timestamp:
            print(f"No new entry since last check (still: {current_timestamp}).")
        else:
            entry_date, readings = parse_entry(latest)
            if entry_date is None:
                print("Latest entry has no valid timestamp -- skipping.")
            else:
                day_name = entry_date.strftime("%A")
                date_str = entry_date.isoformat()

                for name in item_names:
                    key = (date_str, name)
                    if key in all_rows:
                        # This date is already in the CSV (e.g. the script
                        # was rerun, or this is a second upload the same
                        # day) -- add the new reading to what's there
                        # instead of replacing it.
                        new_total = round(all_rows[key]["Sales"] + readings[name], 2)
                    else:
                        new_total = readings[name]
                    all_rows[key] = {"Day": day_name, "Sales": new_total}

                save_all_rows(all_rows)
                last_seen_timestamp = current_timestamp
                save_last_seen_timestamp(current_timestamp)
                print(f"Logged entry for {date_str} ({day_name}): {readings}")

    except Exception as e:
        print(f"Error: {e}")

    time.sleep(60)
