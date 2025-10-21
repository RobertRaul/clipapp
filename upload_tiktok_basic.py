"""
upload_tiktok_basic.py
Sube videos a TikTok mediante la API oficial (sin publicarlos automáticamente).
Compatible con los scopes: user.info.basic, video.upload
"""

import os
import requests
import logging
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

TIKTOK_CLIENT_KEY = os.getenv("TIKTOK_CLIENT_KEY")
TIKTOK_ACCESS_TOKEN = os.getenv("TIKTOK_ACCESS_TOKEN")
TIKTOK_UPLOAD_URL = "https://open-api.tiktok.com/share/video/upload/"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)


def upload_tiktok_video(filepath: str, title: str = "", tags=None):
    """
    Sube un video corto a TikTok (modo upload, sin publicación automática).
    Retorna el upload_id y el enlace de TikTok Studio para completarlo.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"No se encontró el archivo: {filepath}")

    if tags is None:
        tags = []

    logging.info(f"🎬 Subiendo video a TikTok: {filepath}")

    headers = {
        "Authorization": f"Bearer {TIKTOK_ACCESS_TOKEN}",
    }

    with open(filepath, "rb") as f:
        files = {"video": f}
        response = requests.post(TIKTOK_UPLOAD_URL, headers=headers, files=files)

    if response.status_code != 200:
        logging.error(f"Error en subida ({response.status_code}): {response.text}")
        return None

    data = response.json()
    upload_id = data.get("data", {}).get("upload_id")

    if not upload_id:
        logging.error(f"No se pudo obtener upload_id: {data}")
        return None

    logging.info(f"✅ Video subido correctamente. upload_id: {upload_id}")

    # Generar enlace para publicación manual
    studio_url = (
        f"https://www.tiktok.com/studio/works/upload?from=api&upload_id={upload_id}"
    )

    logging.info(f"➡️ Completa la publicación aquí:\n{studio_url}")

    return {
        "upload_id": upload_id,
        "studio_url": studio_url,
        "status": "uploaded"
    }


if __name__ == "__main__":
    # Ejemplo de uso
    video = "videos/test_clip.mp4"
    result = upload_tiktok_video(video, "Prueba automática desde API", ["kick", "gaming", "shorts"])
    if result:
        print(f"\nAbre este enlace para publicar manualmente:\n{result['studio_url']}")
