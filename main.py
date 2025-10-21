from auth_youtube import get_youtube_client
from upload_youtube import upload_short
from upload_tiktok_basic import upload_tiktok_video

# 1. YouTube
youtube = get_youtube_client("canal_gaming")
upload_short(youtube, "videos/clip1.mp4", "Jugadón #Shorts", "Descripción...", ["kick", "gaming"])

# 2. TikTok
upload_tiktok_video("videos/clip1.mp4", "Jugadón insano 🔥", ["valorant", "kick", "shorts"])
