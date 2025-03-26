import json
import csv
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

MIN_MS_PLAYED = int(os.getenv("MIN_MS_PLAYED", "30000"))
OUTPUT_CSV = os.getenv("OUTPUT_CSV", "spotify_filtered_tracks.csv")
LISTENBRAINZ_TOKEN = os.getenv("LISTENBRAINZ_TOKEN")

# Validate required values
if not LISTENBRAINZ_TOKEN:
    raise ValueError("❌ LISTENBRAINZ_TOKEN is missing from .env")

files = [
    f.strip() for f in os.getenv("SPOTIFY_HISTORY_FILES", "").split(",") if f.strip()
]

if not files:
    raise ValueError("❌ SPOTIFY_HISTORY_FILES is not set or empty in the .env file.")

# We'll collect all valid tracks here
filtered_tracks = []

for file_path in files:
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        for entry in data:
            if entry.get("ms_played", 0) > MIN_MS_PLAYED and entry.get(
                "master_metadata_track_name"
            ):
                filtered_tracks.append(
                    {
                        "timestamp": entry["ts"],
                        "track_name": entry["master_metadata_track_name"],
                        "artist": entry["master_metadata_album_artist_name"],
                        "album": entry["master_metadata_album_album_name"],
                        "ms_played": entry["ms_played"],
                        "track_uri": entry["spotify_track_uri"],
                    }
                )

# Output CSV
output_file = "spotify_filtered_tracks.csv"
with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
    fieldnames = [
        "timestamp",
        "track_name",
        "artist",
        "album",
        "ms_played",
        "track_uri",
    ]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    for track in filtered_tracks:
        writer.writerow(track)

print(f"✅ Done! {len(filtered_tracks)} tracks written to {output_file}")
