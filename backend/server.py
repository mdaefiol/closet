import argparse
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PUBLIC_FILES = {
    "/": "/frontend/index.html",
    "/index.html": "/frontend/index.html",
    "/styles.css": "/frontend/styles.css",
    "/app.js": "/frontend/app.js",
    "/catalogo.json": "/data/catalogo.json",
}
ALLOWED_IMAGE_CATEGORIES = {"bottoms", "tops", "shoes", "purses"}
IMAGE_FILENAME = re.compile(r"[A-Za-z0-9_-]+\.(?:jpg|jpeg|png|webp)", re.IGNORECASE)


class ClosetHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PROJECT_ROOT), **kwargs)

    def end_headers(self):
        if self.path == PUBLIC_FILES["/catalogo.json"]:
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        request_path = unquote(urlsplit(self.path).path)

        if request_path in PUBLIC_FILES:
            self.path = PUBLIC_FILES[request_path]
            return super().do_GET()

        parts = request_path.strip("/").split("/")
        if (
            len(parts) == 3
            and parts[0] == "images"
            and parts[1] in ALLOWED_IMAGE_CATEGORIES
            and IMAGE_FILENAME.fullmatch(parts[2])
            and (PROJECT_ROOT / parts[0] / parts[1] / parts[2]).is_file()
        ):
            self.path = request_path
            return super().do_GET()

        if (
            len(parts) == 4
            and parts[0] == "images"
            and parts[1] == "filtered"
            and parts[2] in ALLOWED_IMAGE_CATEGORIES
            and IMAGE_FILENAME.fullmatch(parts[3])
            and (PROJECT_ROOT / parts[0] / parts[1] / parts[2] / parts[3]).is_file()
        ):
            self.path = request_path
            return super().do_GET()

        self.send_error(404, "Arquivo não encontrado")


def main():
    parser = argparse.ArgumentParser(description="Servidor local do armário virtual")
    parser.add_argument("--host", default="127.0.0.1", help="Endereço de rede (padrão: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Porta HTTP (padrão: 8000)")
    args = parser.parse_args()

    with ThreadingHTTPServer((args.host, args.port), ClosetHandler) as server:
        print(f"Armário disponível em http://{args.host}:{args.port}")
        print("Pressione Ctrl+C para encerrar.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")


if __name__ == "__main__":
    main()
