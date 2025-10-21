"""
upload_youtube.py
Automatiza la subida de videos (Shorts incluidos) a YouTube usando la API oficial.
Requiere un archivo 'client_secret.json' obtenido desde Google Cloud Console.
"""

import os
import time
import ffmpeg
import logging
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError


# ==============================
# CONFIGURACIÓN GLOBAL
# ==============================

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN_PATH = "token.json"
CLIENT_SECRET = "client_secret.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)


# ==============================
# AUTENTICACIÓN
# ==============================

def get_youtube_client():
    """
    Obtiene o refresca el token de autenticación OAuth2.
    Devuelve un cliente YouTube listo para usar.
    """
    creds = None
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, "w") as token:
            token.write(creds.to_json())
    youtube = build("youtube", "v3", credentials=creds)
    return youtube


# ==============================
# UTILIDADES
# ==============================

def is_short(filepath):
    """
    Verifica si un video cumple las condiciones para ser un Short:
    - Duración <= 60 segundos
    - Aspect ratio vertical (9:16 aprox)
    """
    probe = ffmpeg.probe(filepath)
    duration = float(probe["format"]["duration"])
    width = int(probe["streams"][0]["width"])
    height = int(probe["streams"][0]["height"])

    aspect_ratio = height / width if width != 0 else 0
    is_vertical = aspect_ratio > 1.3  # tolerancia

    return duration <= 60.0 and is_vertical


# ==============================
# UPLOAD FUNCTION
# ==============================

def upload_short(youtube, filepath, title, desc="", tags=None, privacy="public"):
    """
    Sube un video corto (Short) a YouTube.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"No se encontró el archivo: {filepath}")

    if tags is None:
        tags = []

    logging.info(f"Subiendo video: {filepath}")

    # Determinar si es Short
    short_flag = is_short(filepath)
    title_with_flag = f"{title} #Shorts" if short_flag else title
    tags = tags + ["Shorts"] if short_flag else tags

    body = {
        "snippet": {
            "title": title_with_flag,
            "description": desc,
            "tags": tags
        },
        "status": {
            "privacyStatus": privacy
        }
    }

    try:
        media = MediaFileUpload(filepath, chunksize=-1, resumable=True)
        request = youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media
        )

        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                logging.info(f"Subida: {int(status.progress() * 100)}%")

        logging.info(f"✅ Video subido correctamente: https://youtube.com/watch?v={response['id']}")
        return response

    except HttpError as e:
        logging.error(f"Error en subida: {e}")
        if e.resp.status in [403, 500, 503]:
            logging.info("Reintentando en 30 segundos...")
            time.sleep(30)
            return upload_short(youtube, filepath, title, desc, tags, privacy)
        else:
            raise


# ==============================
# EJEMPLO DE USO DIRECTO
# ==============================

if __name__ == "__main__":
    youtube = get_youtube_client()

    # Ejemplo de subida
    clip_path = "videos/clip_final.mp4"
    clip_title = "Jugadón insano en Valorant"
    clip_desc = "Clips automáticos generados desde Kick. #Shorts"
    clip_tags = ["valorant", "kick", "gaming"]

    upload_short(youtube, clip_path, clip_title, clip_desc, clip_tags)
