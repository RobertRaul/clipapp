"""
kick_fetcher.py
Descarga los clips más recientes de uno o varios canales de Kick.
"""

import os
import json
import requests
from datetime import datetime

CONFIG_PATH = "config.json"

def load_config():
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)

def get_kick_clips(channel: str, limit: int = 5):
    """
    Obtiene metadatos de los clips recientes de un canal Kick.
    """
    url = f"https://kick.com/api/v2/channels/{channel}/clips?limit={limit}"
    res = requests.get(url)

    if res.status_code != 200:
        print(f"⚠️ Error obteniendo clips de {channel}: {res.status_code}")
        return []

    data = res.json().get("data", [])
    return [
        {
            "title": c["slug"],
            "url": c["clip_url"],
            "duration": c["duration"],
            "created_at": c["created_at"],
            "channel": channel
        }
        for c in data
    ]


def download_clip(clip, download_path="videos/raw/"):
    """
    Descarga el clip en formato MP4.
    """
    os.makedirs(download_path, exist_ok=True)
    filename = f"{clip['channel']}_{clip['title']}.mp4"
    filepath = os.path.join(download_path, filename)

    print(f"⬇️ Descargando: {clip['url']}")

    res = requests.get(clip["url"], stream=True)
    if res.status_code == 200:
        with open(filepath, "wb") as f:
            for chunk in res.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"✅ Guardado en {filepath}")
        return filepath
    else:
        print(f"❌ Error descargando clip: {res.status_code}")
        return None


def fetch_and_download_all():
    """
    Lee la configuración y descarga los clips más recientes de cada canal.
    """
    cfg = load_config()
    all_clips = []

    for channel in cfg["kick_channels"]:
        clips = get_kick_clips(channel, cfg.get("clip_limit", 5))
        for clip in clips:
            path = download_clip(clip, cfg.get("download_path", "videos/raw/"))
            if path:
                clip["local_path"] = path
                all_clips.append(clip)

    print(f"\n🎯 Total clips descargados: {len(all_clips)}")
    return all_clips


if __name__ == "__main__":
    clips = fetch_and_download_all()
    print(json.dumps(clips, indent=2))
