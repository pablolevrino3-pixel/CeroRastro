"""Genera el icono de CeroRastro."""

from pathlib import Path

from PIL import Image, ImageDraw

SIZE = 256
TEAL = (0, 194, 168, 255)
DARK = (21, 22, 25, 255)
WHITE = (232, 232, 234, 255)


def build_image() -> Image.Image:
    image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (8, 8, SIZE - 8, SIZE - 8), radius=56, fill=DARK, outline=TEAL, width=6
    )
    draw.ellipse((58, 58, SIZE - 58, SIZE - 58), outline=TEAL, width=18)
    draw.line((92, 164, 164, 92), fill=TEAL, width=18)
    draw.ellipse((116, 116, 140, 140), fill=WHITE)

    return image


def main() -> None:
    image = build_image()
    assets = Path(__file__).resolve().parent.parent / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    image.save(assets / "icon.png")
    image.save(
        assets / "icon.ico",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print(f"Icono creado en {assets / 'icon.ico'}")


if __name__ == "__main__":
    main()
