import json
import math
from io import BytesIO
from pathlib import Path
from typing import Any

from PIL import Image
from rembg import new_session, remove


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = PROJECT_ROOT / "data" / "catalogo.json"
CANVAS_SIZE = (1024, 1024)
IMAGE_CATEGORIES = {"bottoms", "tops", "shoes", "purses"}
SUPPORTED_SOURCE_FORMATS = {".jpg", ".jpeg", ".png", ".webp"}


def resolve_catalog_image(
    image_path: str, category: str, *, filtered: bool
) -> Path:
    relative_path = Path(image_path)
    if relative_path.is_absolute():
        raise ValueError(f"O caminho da imagem precisa ser relativo: {image_path}")

    expected_prefix = (
        ("images", "filtered", category) if filtered else ("images", category)
    )
    if relative_path.parts[: len(expected_prefix)] != expected_prefix:
        raise ValueError(
            f"O caminho precisa começar com {'/'.join(expected_prefix)}: {image_path}"
        )

    resolved_path = (PROJECT_ROOT / relative_path).resolve()
    expected_directory = PROJECT_ROOT.joinpath(*expected_prefix).resolve()
    try:
        resolved_path.relative_to(PROJECT_ROOT)
        resolved_path.relative_to(expected_directory)
    except ValueError as error:
        raise ValueError(
            f"O caminho da imagem precisa permanecer em {'/'.join(expected_prefix)}: {image_path}"
        ) from error

    if filtered:
        if resolved_path.suffix.lower() != ".png":
            raise ValueError(f"A imagem tratada precisa ser PNG: {image_path}")
    elif resolved_path.suffix.lower() not in SUPPORTED_SOURCE_FORMATS:
        raise ValueError(f"Formato de imagem não suportado: {image_path}")

    return resolved_path


def validate_rotation(rotation_value: Any) -> float:
    if isinstance(rotation_value, bool) or not isinstance(rotation_value, (int, float)):
        raise ValueError("A rotação precisa ser um número.")
    try:
        rotation_degrees = float(rotation_value)
    except OverflowError as error:
        raise ValueError("A rotação precisa estar entre -360 e 360 graus.") from error
    if not math.isfinite(rotation_degrees) or abs(rotation_degrees) > 360:
        raise ValueError("A rotação precisa estar entre -360 e 360 graus.")
    return rotation_degrees


def make_catalog_image(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    alpha_bounds = image.getchannel("A").getbbox()
    if alpha_bounds is None:
        raise ValueError("A remoção do fundo não encontrou a peça na imagem.")

    image = image.crop(alpha_bounds)
    image.thumbnail((CANVAS_SIZE[0] - 64, CANVAS_SIZE[1] - 64), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", CANVAS_SIZE, (0, 0, 0, 0))
    offset = (
        (CANVAS_SIZE[0] - image.width) // 2,
        (CANVAS_SIZE[1] - image.height) // 2,
    )
    canvas.alpha_composite(image, offset)
    return canvas


def process_piece(
    piece: dict[str, Any], session: Any
) -> Path:
    piece_id = piece.get("id", "sem-id")
    category = piece.get("categoria")
    if category not in IMAGE_CATEGORIES:
        raise ValueError(f"{piece_id}: categoria inválida: {category}")

    source_value = piece.get("imagem_original")
    output_value = piece.get("imagem_filtrada")
    if not isinstance(source_value, str) or not isinstance(output_value, str):
        raise ValueError(f"{piece_id}: informe imagem_original e imagem_filtrada no JSON.")
    validate_rotation(piece.get("rotacao_graus"))

    source_path = resolve_catalog_image(source_value, category, filtered=False)
    output_path = resolve_catalog_image(output_value, category, filtered=True)
    if not source_path.is_file():
        raise FileNotFoundError(f"{piece_id}: foto original não encontrada: {source_value}")

    removed_background = remove(source_path.read_bytes(), session=session)
    with Image.open(BytesIO(removed_background)) as image:
        catalog_image = make_catalog_image(image)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    catalog_image.save(output_path, format="PNG", optimize=True)
    print(f"{piece_id}: imagem tratada salva em {output_value}")
    return output_path


def main() -> None:
    pieces = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    if not isinstance(pieces, list):
        raise ValueError("catalogo.json precisa conter uma lista de peças.")
    if not pieces:
        print("Nenhuma peça para processar.")
        return

    print("Carregando o modelo local de remoção de fundo...")
    session = new_session("u2netp")
    for piece in pieces:
        if not isinstance(piece, dict):
            raise ValueError("Cada item de catalogo.json precisa ser um objeto.")
        process_piece(piece, session)

    print(f"Processamento concluído: {len(pieces)} peça(s).")


if __name__ == "__main__":
    main()
