import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend import server


class ServerTests(unittest.TestCase):
    def test_resolve_asset_only_maps_existing_safe_files(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            assets = root / "frontend" / "assets"
            assets.mkdir(parents=True)
            (assets / "boneco.png").write_bytes(b"png")

            with patch.object(server, "PROJECT_ROOT", root):
                self.assertEqual(
                    server.resolve_asset("/assets/boneco.png"),
                    "/frontend/assets/boneco.png",
                )
                self.assertIsNone(server.resolve_asset("/assets/ausente.png"))
                self.assertIsNone(server.resolve_asset("/assets/boneco.exe"))
                self.assertIsNone(server.resolve_asset("/assets/../catalogo.json"))

    def test_local_addresses_ignores_public_and_loopback_addresses(self):
        infos = [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 0)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.168.1.12", 0)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.168.1.12", 0)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", 0)),
        ]
        with (
            patch.object(server.socket, "gethostname", return_value="meu-pc"),
            patch.object(server.socket, "getaddrinfo", return_value=infos),
        ):
            self.assertEqual(server.local_addresses(), ["192.168.1.12"])


if __name__ == "__main__":
    unittest.main()
