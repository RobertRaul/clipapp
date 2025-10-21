"""
tiktok_auth.py
Flujo completo para obtener el ACCESS_TOKEN y REFRESH_TOKEN de TikTok (sin emojis)
"""

import os
import webbrowser
import requests
from urllib.parse import urlencode, urlparse, parse_qs
from http.server import BaseHTTPRequestHandler, HTTPServer
from dotenv import load_dotenv

load_dotenv()

CLIENT_KEY = os.getenv("TIKTOK_CLIENT_KEY")
CLIENT_SECRET = os.getenv("TIKTOK_CLIENT_SECRET")
REDIRECT_URI = "http://127.0.0.1:8080"
PORT = 8080


class OAuthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = urlparse(self.path).query
        params = parse_qs(query)
        if "code" in params:
            self.server.auth_code = params["code"][0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"<h2>Autenticacion completada. Puedes cerrar esta ventana.</h2>")
        else:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"<h2>Error: no se recibio codigo de autorizacion.</h2>")


def get_auth_code():
    scopes = "user.info.basic,video.upload"
    params = {
        "client_key": CLIENT_KEY,
        "scope": scopes,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "state": "clipapp123"
    }

    url = f"https://www.tiktok.com/auth/authorize?{urlencode(params)}"
    print("\nAbre este enlace si no se abre automaticamente:")
    print(url)
    print("")

    webbrowser.open(url)

    httpd = HTTPServer(("127.0.0.1", PORT), OAuthHandler)
    print("Esperando autenticacion en el navegador...")
    httpd.handle_request()
    return getattr(httpd, "auth_code", None)


def exchange_code_for_token(auth_code):
    url = "https://open-api.tiktok.com/oauth/access_token/"
    data = {
        "client_key": CLIENT_KEY,
        "client_secret": CLIENT_SECRET,
        "code": auth_code,
        "grant_type": "authorization_code"
    }

    resp = requests.post(url, data=data)
    if resp.status_code != 200:
        print("Error al solicitar token:", resp.text)
        return None

    data = resp.json().get("data", {})
    access_token = data.get("access_token")
    refresh_token = data.get("refresh_token")

    print("\nTOKEN GENERADO CON EXITO:")
    print("TIKTOK_ACCESS_TOKEN =", access_token)
    print("TIKTOK_REFRESH_TOKEN =", refresh_token)

    # Guardar en .env
    with open(".env", "a", encoding="utf-8") as f:
        f.write(f"\nTIKTOK_ACCESS_TOKEN={access_token}")
        f.write(f"\nTIKTOK_REFRESH_TOKEN={refresh_token}")

    print("\nTokens añadidos al archivo .env")
    return data


if __name__ == "__main__":
    print("Iniciando proceso de autenticacion TikTok...")
    code = get_auth_code()
    if code:
        print("Authorization code:", code)
        exchange_code_for_token(code)
    else:
        print("No se recibio codigo de autorizacion.")
