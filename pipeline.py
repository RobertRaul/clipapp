from kick_fetcher import fetch_and_download_all
from upload_youtube import upload_short
from upload_tiktok_basic import upload_tiktok_video
from auth_youtube import get_youtube_client

def main():
    youtube = get_youtube_client("canal_gaming")

    clips = fetch_and_download_all()
    for clip in clips:
        title = f"{clip['channel']} - {clip['title']}"
        desc = f"Clip automático desde Kick ({clip['channel']}) #Shorts"
        tags = ["kick", clip["channel"], "gaming"]

        # Subir a YouTube
        upload_short(youtube, clip["local_path"], title, desc, tags)

        # Subir a TikTok (draft)
        upload_tiktok_video(clip["local_path"], title, tags)

if __name__ == "__main__":
    main()
