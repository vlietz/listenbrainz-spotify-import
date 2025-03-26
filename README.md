# 🎧 Spotify to ListenBrainz Import Tool

This tool helps you transfer your Spotify listening history to [ListenBrainz](https://listenbrainz.org) in two steps:

1. **Parse your Spotify listening history** (keeping only songs you listened to for at least `X` seconds)
2. **Submit** those listens to your ListenBrainz account using the public API

---

## 📦 Contents

- `parse_spotify_history.py`: Parses raw Spotify JSON files and filters out short listens
- `add_to_listenbrainz.py`: Submits listens to ListenBrainz in batches of 1000 with local caching
- `.env`: Config file for controlling filters and file paths

---

## ⚙️ Setup

### 1. 🔐 Install dependencies

```bash
pip install -r requirements.txt
```

You’ll need:

- `requests`
- `python-dotenv`

> Or just install manually:
>
> ```bash
> pip install requests python-dotenv
> ```

---

### 2. 📥 Request your Spotify listening history

Spotify allows you to download all your personal data, including detailed streaming history.

#### How to request it:

1. Go to [Spotify Privacy Settings](https://www.spotify.com/account/privacy/)
2. Click **“Request your data”**
3. Wait for an email (can take a few days)
4. Download the ZIP file
5. Extract it and copy the streaming history files (e.g. `Streaming_History_Audio_0.json`, `Streaming_History_Audio_1.json`, ...) into this project folder

---

### 3. 🛠 Configure `.env`

Create a `.env` file in the same folder and add:

```dotenv
# Minimum number of milliseconds a track must be played to be included
MIN_MS_PLAYED=30000

# Comma-separated list of Spotify history files
SPOTIFY_HISTORY_FILES=Streaming_History_Audio_0.json,Streaming_History_Audio_1.json

# Output CSV file name
OUTPUT_CSV=spotify_filtered_tracks.csv

# Your ListenBrainz user token (https://listenbrainz.org/profile/)
LISTENBRAINZ_TOKEN=your_listenbrainz_user_token_here
```

---

## 🚀 Step-by-Step Usage

### Step 1: Parse your Spotify data

```bash
python parse_spotify_history.py
```

This will:

- Load all files listed in `SPOTIFY_HISTORY_FILES`
- Filter out all tracks shorter than `MIN_MS_PLAYED`
- Write the result to `OUTPUT_CSV` (default: `spotify_filtered_tracks.csv`)

---

### Step 2: Upload to ListenBrainz

```bash
python add_to_listenbrainz.py
```

This will:

- Read from `OUTPUT_CSV`
- Submit listens to ListenBrainz in batches of 1000
- Skip duplicates using a cache (`submitted_listens_cache.json`)
- Resume automatically if interrupted or rate-limited

---

## 💾 Caching & Safety

- The script stores hashes of submitted listens in `submitted_listens_cache.json`
- If interrupted or rate-limited (HTTP 429), you can re-run the script safely — it will **skip already-submitted listens**

---

## 🛠 Tips

- Don’t forget to keep your `.env` file private (add it to `.gitignore` if versioning)
- If your data has multiple listen records for the same song, each listen will still be imported separately (as intended)

---

## 🧼 Example Project Structure

```
.
├── add_to_listenbrainz.py
├── parse_spotify_history.py
├── .env
├── spotify_filtered_tracks.csv
├── submitted_listens_cache.json
├── Streaming_History_Audio_0.json
├── Streaming_History_Audio_1.json
└── requirements.txt
```
