import argparse
import ipaddress
import re
import socket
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
ASSET_FILENAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\.(?:png|svg|jpg|jpeg|webp)", re.IGNORECASE)


def resolve_asset(request_path):
    """Map a safe /assets/<file> request to a frontend asset, or return None."""
    parts = request_path.strip("/").split("/")
    if len(parts) != 2 or parts[0] != "assets" or not ASSET_FILENAME.fullmatch(parts[1]):
        return None
    asset_path = PROJECT_ROOT / "frontend" / "assets" / parts[1]
    return f"/frontend/assets/{parts[1]}" if asset_path.is_file() else None


def local_addresses():
    """Private IPv4 addresses of this machine, for opening the site on the iPad."""
    addresses = set()
    try:
        for family, _, _, _, sockaddr in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = sockaddr[0]
            parsed = ipaddress.ip_address(ip)
            if not parsed.is_loopback and (parsed.is_private or parsed.is_link_local):
                addresses.add(ip)
    except OSError:
        pass
    return sorted(addresses)


class ClosetHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PROJECT_ROOT), **kwargs)

    def end_headers(self):
        if self.path.startswith(("/frontend/", "/data/")):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        request_path = unquote(urlsplit(self.path).path)

        if request_path in PUBLIC_FILES:
            self.path = PUBLIC_FILES[request_path]
            return super().do_GET()

        asset_path = resolve_asset(request_path)
        if asset_path:
            self.path = asset_path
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
    parser.add_argument(
        "--wifi",
        action="store_true",
        help="Escuta na rede local para abrir no iPad/celular pelo Wi-Fi de casa",
    )
    args = parser.parse_args()

    host = "0.0.0.0" if args.wifi else args.host

    with ThreadingHTTPServer((host, args.port), ClosetHandler) as server:
        display_host = "127.0.0.1" if host in {"0.0.0.0", ""} else host
        print(f"Armário disponível em http://{display_host}:{args.port}")
        if host in {"0.0.0.0", ""}:
            addresses = local_addresses()
            if addresses:
                print("No iPad/celular (mesmo Wi-Fi), use:")
                for address in addresses:
                    print(f"  http://{address}:{args.port}")
            else:
                print("Para o iPad, descubra o IP do PC com ipconfig e use http://IP_DO_PC:8000")
        print("Pressione Ctrl+C para encerrar.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")


if __name__ == "__main__":
    main()
