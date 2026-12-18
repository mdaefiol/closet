"""Gera uma guia transparente para desenhar o boneco no Procreate.

A guia usa a mesma proporção (360 x 500) e as mesmas áreas das camadas de
roupa do provador 2D. Ela fica em frontend/assets/guia-procreate.png.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SCALE = 3
CANVAS = (360 * SCALE, 500 * SCALE)
OUTPUT = Path(__file__).resolve().parents[1] / "frontend" / "assets" / "guia-procreate.png"

BODY_PARTS = [
    [(150, 258), (140, 420), (139, 452), (162, 452), (166, 350), (178, 262)],
    [(210, 258), (220, 420), (221, 452), (198, 452), (194, 350), (182, 262)],
    [(137, 125), (105, 173), (89, 247), (101, 258), (113, 190), (128, 142)],
    [(223, 125), (255, 173), (271, 247), (259, 258), (247, 190), (232, 142)],
    [(136, 124), (180, 113), (224, 124), (218, 172), (208, 218), (221, 254), (139, 254), (152, 218), (142, 172)],
]

ZONES = [
    ("tops", "blusa", (41, 80, 319, 280), (49, 91, 74, 255)),
    ("bottoms", "parte de baixo", (14, 205, 346, 415), (59, 110, 165, 255)),
    ("shoes", "sapatos", (104, 370, 256, 495), (196, 107, 44, 255)),
    ("purses", "bolsa", (155, 155, 328, 395), (122, 77, 161, 255)),
]


def scaled(points):
    return [(x * SCALE, y * SCALE) for x, y in points]


def scaled_box(box):
    return tuple(value * SCALE for value in box)


def dashed_rectangle(draw, box, color, width=3, dash=14, gap=10):
    x0, y0, x1, y1 = box
    for start in range(x0, x1, dash + gap):
        end = min(start + dash, x1)
        draw.line([(start, y0), (end, y0)], fill=color, width=width)
        draw.line([(start, y1), (end, y1)], fill=color, width=width)
    for start in range(y0, y1, dash + gap):
        end = min(start + dash, y1)
        draw.line([(x0, start), (x0, end)], fill=color, width=width)
        draw.line([(x1, start), (x1, end)], fill=color, width=width)


def load_font():
    try:
        return ImageFont.load_default(size=22)
    except TypeError:
        return ImageFont.load_default()


def build_guide():
    image = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    draw = ImageDraw.Draw(image, "RGBA")
    font = load_font()

    for part in BODY_PARTS:
        draw.polygon(scaled(part), fill=(214, 183, 162, 70), outline=(143, 118, 103, 150), width=2)
    draw.rectangle(scaled([(167, 86), (193, 122)]), fill=(214, 183, 162, 70))
    draw.ellipse(scaled([(150, 19), (210, 95)]), fill=(214, 183, 162, 70), outline=(143, 118, 103, 150), width=2)

    for name, label, zone, color in ZONES:
        box = scaled_box(zone)
        draw.rectangle(box, fill=(*color[:3], 18))
        dashed_rectangle(draw, box, color)
        draw.text((box[0] + 8, box[1] + 6), f"{name}: {label}", fill=color, font=font)

    return image


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    build_guide().save(OUTPUT)
    print(f"Guia salva em {OUTPUT}")


if __name__ == "__main__":
    main()
