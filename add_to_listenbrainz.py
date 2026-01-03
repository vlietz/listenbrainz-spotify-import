import csv
import os
import json
import time
import hashlib
import requests
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# === Configuration ===
CSV_FILE = os.path.expanduser(os.getenv("OUTPUT_CSV", "spotify_filtered_tracks.csv"))
CACHE_FILE = "submitted_listens_cache.json"
LISTENBRAINZ_TOKEN = os.getenv("LISTENBRAINZ_TOKEN")
if not LISTENBRAINZ_TOKEN:
    raise ValueError("LISTENBRAINZ_TOKEN not found in .env file")

BATCH_SIZE = 1000
API_URL = "https://api.listenbrainz.org/1/submit-listens"

# === Load cache of already submitted listens (as hashes) ===
if Path(CACHE_FILE).exists():
    with open(CACHE_FILE, "r") as f:
        submitted_cache = set(json.load(f))
else:
    submitted_cache = set()


def generate_listen_hash(row):
    """Creates a unique hash per individual listen"""
    base = f"{row['timestamp']}|{row['track_name']}|{row['artist']}|{row['album']}|{row['track_uri']}"
    return hashlib.md5(base.encode("utf-8")).hexdigest()


# === Read CSV and filter new listens ===
new_listens = []
listen_hashes = []

with open(CSV_FILE, newline="", encoding="utf-8") as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        listen_hash = generate_listen_hash(row)
        if listen_hash in submitted_cache:
            continue
        try:
            listened_at = int(
                datetime.strptime(row["timestamp"], "%Y-%m-%dT%H:%M:%SZ").timestamp()
            )
        except Exception as e:
            print(f"⚠️ Skipping invalid timestamp: {row['timestamp']}")
            continue
        new_listens.append(
            {
                "listened_at": listened_at,
                "track_metadata": {
                    "artist_name": row["artist"],
                    "track_name": row["track_name"],
                    "release_name": row["album"],
                    "additional_info": {"recording_msid": row["track_uri"]},
                },
            }
        )
        listen_hashes.append(listen_hash)

print(f"📁 Cache already contains {len(submitted_cache)} entries.")
print(f"🎵 Found {len(new_listens)} new listens to submit.")

# === Prepare headers ===
headers = {
    "Authorization": f"Token {LISTENBRAINZ_TOKEN}",
    "Content-Type": "application/json",
}

# === Submit in batches ===
for i in range(0, len(new_listens), BATCH_SIZE):
    batch = new_listens[i : i + BATCH_SIZE]
    batch_hashes = listen_hashes[i : i + BATCH_SIZE]

    payload = {"listen_type": "import", "payload": batch}

    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            print(f"✅ Submitted batch {i // BATCH_SIZE + 1}: {len(batch)} listens")

            # 💾 Add hashes of successful batch to cache
            submitted_cache.update(batch_hashes)
            with open(CACHE_FILE, "w") as f:
                json.dump(list(submitted_cache), f)

            time.sleep(10)
            break  # Success, exit retry loop

        except requests.exceptions.HTTPError as e:
            print(f"❌ HTTP Error {e.response.status_code}: {e.response.text}")

            headers = e.response.headers
            print("\n📊 Rate limit headers:")
            for key in ["X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset"]:
                if key in headers:
                    print(f"  {key}: {headers[key]}")

            if e.response.status_code == 429:
                print("🚦 Rate limit hit. Try again later.")
            break  # Don't retry HTTP errors
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                print(f"❌ Connection error: {e}. Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                print(f"❌ Connection error after {max_retries} attempts: {e}")
                break
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            break
