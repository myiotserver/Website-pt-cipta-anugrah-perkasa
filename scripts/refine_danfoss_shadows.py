#!/usr/bin/env python3
"""Create print-safe Danfoss render assets with restrained contact shadows.

The supplied WebP renders already have transparent backgrounds, but their baked-in
shadows contain hard black edges and green/blue alpha fringing.  This utility
removes only the bottom-most baked-in shadow and layers a neutral, blurred
contact shadow behind the product.  PNG is deliberately used for the output so
the soft alpha is preserved by the HTML-to-PDF renderer.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
RENDERS = ROOT / "assets" / "catalog" / "renders"

# The cut line sits just below each product's feet.  It is intentionally
# series-specific because the source renders have different viewpoints.
PRODUCTS = {
    "danfoss-ic2": {"cut": 680, "trim_from": 640, "left": 305, "right": 700, "cx": 500, "width": 360},
    "danfoss-fc280": {"cut": 696, "trim_from": 630, "left": 285, "right": 707, "cx": 500, "width": 380},
    "danfoss-fc302": {"cut": 704, "trim_from": 650, "left": 355, "right": 645, "cx": 500, "width": 300},
    "danfoss-fc202": {"cut": 714, "trim_from": 620, "left": 295, "right": 700, "cx": 500, "width": 390},
    "danfoss-fc102": {"cut": 710, "trim_from": 660, "left": 310, "right": 680, "cx": 500, "width": 330},
    "danfoss-mcd600": {"cut": 670, "trim_from": 620, "left": 315, "right": 670, "cx": 500, "width": 390},
}


def remove_baked_shadow(image: Image.Image, cut: int, trim_from: int, left: int, right: int) -> Image.Image:
    """Fade out the artefact below a product without hard-cropping its feet."""
    rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")
    # The coloured fringe is outside the physical footprint of the product.
    # Removing it before the bottom fade avoids a visible rectangular crop.
    trim = Image.new("L", rgba.size, 255)
    draw_trim = ImageDraw.Draw(trim)
    draw_trim.rectangle((0, trim_from, left - 1, rgba.height), fill=0)
    draw_trim.rectangle((right + 1, trim_from, rgba.width, rgba.height), fill=0)
    alpha = Image.composite(alpha, Image.new("L", rgba.size), trim)
    # Four pixels of feathering keeps the lower product edge anti-aliased.
    fade = Image.new("L", rgba.size, 255)
    draw = ImageDraw.Draw(fade)
    draw.rectangle((0, cut, rgba.width, rgba.height), fill=0)
    for y in range(4):
        draw.line((0, cut - 4 + y, rgba.width, cut - 4 + y), fill=255 - (y + 1) * 51)
    rgba.putalpha(Image.composite(alpha, Image.new("L", rgba.size), fade))
    return rgba


def contact_shadow(size: tuple[int, int], cx: int, cut: int, width: int) -> Image.Image:
    """Return a subtle neutral oval shadow, sized for a catalogue thumbnail."""
    shadow_alpha = Image.new("L", size)
    draw = ImageDraw.Draw(shadow_alpha)
    height = max(18, round(width * 0.13))
    top = cut - round(height * 0.28)
    draw.ellipse((cx - width // 2, top, cx + width // 2, top + height), fill=58)
    shadow_alpha = shadow_alpha.filter(ImageFilter.GaussianBlur(radius=9))

    shadow = Image.new("RGBA", size, (34, 38, 42, 0))
    shadow.putalpha(shadow_alpha)
    return shadow


def refine(series_id: str, options: dict[str, int]) -> None:
    source = RENDERS / f"{series_id}.webp"
    target = RENDERS / f"{series_id}.png"
    if not source.is_file():
        raise FileNotFoundError(source)

    with Image.open(source) as raw:
        product = remove_baked_shadow(raw, options["cut"], options["trim_from"], options["left"], options["right"])
        result = Image.alpha_composite(
            contact_shadow(product.size, options["cx"], options["cut"], options["width"]),
            product,
        )
        result.save(target, format="PNG", optimize=True)
    print(f"[OK] {target.relative_to(ROOT)}")


def main() -> None:
    for series_id, options in PRODUCTS.items():
        refine(series_id, options)


if __name__ == "__main__":
    main()
