import requests

def get_kick_clips(channel="davooxeneize", limit=10):
    url = f"https://kick.com/api/v2/channels/{channel}/clips?limit={limit}"
    res = requests.get(url)
    clips = res.json()["data"]
    return [{
        "title": c["slug"],
        "video_url": c["clip_url"],
        "duration": c["duration"],
        "created_at": c["created_at"]
    } for c in clips]

clips = get_kick_clips("xqc", 5)
