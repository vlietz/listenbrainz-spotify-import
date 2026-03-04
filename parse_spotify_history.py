import json
import csv
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

MIN_MS_PLAYED = int(os.getenv("MIN_MS_PLAYED", "30000"))
OUTPUT_CSV = os.path.expanduser(os.getenv("OUTPUT_CSV", "spotify_filtered_tracks.csv"))
LISTENBRAINZ_TOKEN = os.getenv("LISTENBRAINZ_TOKEN")

# Validate required values
if not LISTENBRAINZ_TOKEN:
    raise ValueError("❌ LISTENBRAINZ_TOKEN is missing from .env")

UNZIPPED_SPOTIFY_FOLDER = os.path.expanduser(os.getenv("UNZIPPED_SPOTIFY_FOLDER"))
if not UNZIPPED_SPOTIFY_FOLDER:
    raise ValueError("❌ UNZIPPED_SPOTIFY_FOLDER is not set in the .env file.")

if not Path(UNZIPPED_SPOTIFY_FOLDER).exists():
    raise ValueError(f"❌ The specified folder does not exist: {UNZIPPED_SPOTIFY_FOLDER}")

files = [str(f) for f in Path(UNZIPPED_SPOTIFY_FOLDER).glob("**/*.json")]
if not files:
    raise ValueError(f"❌ No JSON files found in the specified folder: {UNZIPPED_SPOTIFY_FOLDER}")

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
output_file = OUTPUT_CSV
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
