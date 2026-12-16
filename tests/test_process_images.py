import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import ANY, patch

from PIL import Image

from backend import process_images


class ProcessImagesTests(unittest.TestCase):
    def test_catalog_image_is_square_transparent_and_keeps_piece_inside_canvas(self):
        source = Image.new("RGBA", (100, 160), (0, 0, 0, 0))
        for x in range(25, 75):
            for y in range(30, 130):
                source.putpixel((x, y), (30, 80, 150, 255))

        result = process_images.make_catalog_image(source)

        self.assertEqual(result.size, process_images.CANVAS_SIZE)
        self.assertEqual(result.getpixel((0, 0)), (0, 0, 0, 0))
        self.assertIsNotNone(result.getchannel("A").getbbox())

    def test_validate_rotation_accepts_negative_degrees(self):
        self.assertEqual(process_images.validate_rotation(-15), -15.0)

    def test_validate_rotation_rejects_values_outside_supported_range(self):
        with self.assertRaisesRegex(ValueError, "entre -360 e 360"):
            process_images.validate_rotation(361)

    def test_catalog_image_path_cannot_escape_its_category(self):
        with self.assertRaisesRegex(ValueError, "permanecer em images/filtered/tops"):
            process_images.resolve_catalog_image(
                "images/filtered/tops/../shoes/item.png",
                "tops",
                filtered=True,
            )

    def test_process_piece_saves_png_and_passes_rotation(self):
        source_image = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
        for x in range(5, 15):
            for y in range(5, 15):
                source_image.putpixel((x, y), (255, 0, 0, 255))
        encoded_source = io.BytesIO()
        source_image.save(encoded_source, format="PNG")

        piece = {
            "id": "test-item",
            "categoria": "purses",
            "imagem_original": "images/purses/source.jpg",
            "imagem_filtrada": "images/filtered/purses/result.png",
            "rotacao_graus": -12,
        }
        with tempfile.TemporaryDirectory() as temporary_directory:
            original_root = process_images.PROJECT_ROOT
            process_images.PROJECT_ROOT = Path(temporary_directory)
            source_path = Path(temporary_directory) / piece["imagem_original"]
            source_path.parent.mkdir(parents=True)
            source_path.write_bytes(b"original")
            try:
                with patch.object(process_images, "remove", return_value=encoded_source.getvalue()) as remove:
                    result_path = process_images.process_piece(piece, object())
                self.assertEqual(result_path.suffix, ".png")
                self.assertTrue(result_path.is_file())
                remove.assert_called_once_with(b"original", session=ANY)
                with Image.open(result_path) as result:
                    self.assertEqual(result.size, process_images.CANVAS_SIZE)
                    self.assertEqual(result.mode, "RGBA")
            finally:
                process_images.PROJECT_ROOT = original_root


if __name__ == "__main__":
    unittest.main()
