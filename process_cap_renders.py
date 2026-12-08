#!/usr/bin/env python3
"""
Batch post-processor for CAP 2026 Product Catalogue Renders.
- Removes solid white background (#FFFFFF) into true RGBA transparency while preserving soft contact shadows
- Resizes & pads cleanly onto a 1600x1200 px (4:3) canvas without stretching proportions
- Saves PNG files into /home/thinkstation/Documents/Website-CAP/assets/catalog/renders/<series-id>.png
- Generates /home/thinkstation/Documents/Website-CAP/assets/catalog/renders/manifest.json
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from PIL import Image

# --- Configuration ---
PROJECT_DIR = Path(__file__).resolve().parent
RAW_INPUT_DIR = PROJECT_DIR / "assets/catalog/raw_renders"
OUTPUT_DIR = PROJECT_DIR / "assets/catalog/renders"
TARGET_SIZE = (1600, 1200)  # 4:3 landscape
PADDING_RATIO = 0.82        # Product occupies ~75-82% of canvas height/width

# Complete 34 series list (with FC51 -> iC2 and MCD500 -> MCD600 updates)
SERIES_CATALOG = [
    # Danfoss Drives
    ("danfoss-ic2", "VLT Micro Drive / iC2-Micro AC Drive"),
    ("danfoss-fc280", "VLT Midi Drive FC 280"),
    ("danfoss-fc302", "VLT AutomationDrive FC 302"),
    ("danfoss-fc202", "VLT AQUA Drive FC 202"),
    ("danfoss-fc102", "VLT HVAC Drive FC 102"),
    ("danfoss-mcd600", "VLT Soft Starter MCD 600"),
    # Festo
    ("festo-dsbc", "DSBC ISO 15552 Pneumatic Cylinder"),
    ("festo-vuvg", "VUVG / VTUG Solenoid Valve Terminal"),
    ("festo-ms", "MS Series Modular Air-Preparation Unit"),
    ("festo-cmmt", "CMMT-AS + EMMT-AS Servo Drive & Motor"),
    # Standart Pompa
    ("sp-eco-snt", "ECO SNT EN 733 End-Suction Pump Set"),
    ("sp-eco-snl", "ECO SNL Vertical In-Line Pump"),
    ("sp-sds", "SDS / SDS-V Double-Suction Split-Case Pump"),
    ("sp-smv", "SMV Vertical Turbine Deep-Well Pump"),
    ("sp-th-cdlf", "TH CDLF Stainless Multi-Pump Booster Set"),
    ("sp-snk-ulfm", "SNK UL/FM Fire-Fighting Pump Set"),
    # Marelli Motori
    ("marelli-ac", "A_C - B_C / B5H Industrial LV Induction Motor"),
    ("marelli-bn", "B_N - B_A - B_Z Hazardous-Area Motor"),
    ("marelli-bw", "B_W - B_WH Welded-Steel Box Frame Motor"),
    ("marelli-cm", "C_M - C_MH Marine-Duty Induction Motor"),
    # Siemens SIMATIC
    ("siemens-s71200g2", "SIMATIC S7-1200 G2 Compact PLC"),
    ("siemens-et200sp", "SIMATIC ET 200SP Distributed I/O"),
    ("siemens-tia", "TIA Portal Engineering Workstation & PLC"),
    # BLIIoT
    ("bliiot-bl101", "BL101 / BL101P Modbus to MQTT Gateway"),
    ("bliiot-bl102", "BL102 / BL102P PLC to MQTT Gateway"),
    ("bliiot-bl190", "BL190 Modbus TCP EdgeIO Controller"),
    ("bliiot-s272", "S272 Cellular M2M RTU"),
    # WIKA Instruments
    ("wika-a10", "A-10 General Industrial Pressure Transmitter"),
    ("wika-s20", "S-20 High-Performance Pressure Transmitter"),
    # Autonics
    ("autonics-cp", "CP Capacitive Proximity Sensor"),
    # VEGA Instruments
    ("vega-puls6x", "VEGAPULS 6X Radar Level Sensor"),
    ("vega-flex", "VEGAFLEX Guided Wave Radar Level Sensor"),
    ("vega-swing", "VEGASWING / VEGAPOINT Tuning-Fork Level Switch"),
    ("vega-bar", "VEGABAR Process Pressure Transmitter"),
]


def white_to_alpha_preserve_shadow(img: Image.Image, white_thresh: int = 248, shadow_softness: int = 35) -> Image.Image:
    """
    Converts near-pure white studio background to transparent alpha while
    retaining natural soft grey contact shadows underneath the product
    and keeping bright white/metallic highlights inside the product opaque.
    """
    from scipy.ndimage import binary_fill_holes, label

    rgba = img.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Luminance & colour neutrality (chroma)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    chroma = np.max(arr[:, :, :3], axis=2) - np.min(arr[:, :, :3], axis=2)

    # Background candidate: very bright and neutral grey/white
    bg_candidate = (lum >= white_thresh) & (chroma <= 10)

    # Keep only background pixels connected to the image border (flood-fill logic)
    labeled, _ = label(bg_candidate)
    border_labels = set(np.unique(labeled[0, :])) | set(np.unique(labeled[-1, :])) |                     set(np.unique(labeled[:, 0])) | set(np.unique(labeled[:, -1]))
    border_labels.discard(0)
    exterior_bg = np.isin(labeled, list(border_labels))

    # Fill interior holes so white product parts (e.g. dials, ceramic diaphragms, white LCDs) stay solid
    solid_subject_mask = ~exterior_bg
    solid_subject_mask = binary_fill_holes(solid_subject_mask)

    # Compute smooth alpha for exterior shadow & anti-aliased edges
    alpha = np.ones_like(lum) * 255.0
    outside = ~solid_subject_mask

    # Soft transition for neutral contact shadows near white
    shadow_alpha = np.clip((255.0 - lum) / float(shadow_softness) * 255.0, 0.0, 255.0)
    # Suppress faint background noise above white_thresh
    shadow_alpha[lum >= white_thresh] = 0.0
    alpha[outside] = shadow_alpha[outside]

    # Un-premultiply dark shadow pixels against white backdrop so shadows render cleanly on any background
    out_arr = arr.copy()
    mask_semi = outside & (alpha > 0) & (alpha < 255)
    a_norm = alpha[mask_semi] / 255.0
    for c in range(3):
        unpremul = (arr[:, :, c][mask_semi] - 255.0 * (1.0 - a_norm)) / np.maximum(a_norm, 0.05)
        out_arr[:, :, c][mask_semi] = np.clip(unpremul, 0.0, 255.0)

    out_arr[:, :, 3] = np.clip(alpha, 0.0, 255.0)
    return Image.fromarray(out_arr.astype(np.uint8), mode="RGBA")


def fit_to_canvas(img: Image.Image, target_size=(1600, 1200), fill_ratio=0.80) -> Image.Image:
    """Crops tight bounding box of non-transparent content and centres on 1600x1200 canvas."""
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)

    tw, th = target_size
    max_w = int(tw * fill_ratio)
    max_h = int(th * fill_ratio)

    scale = min(max_w / img.width, max_h / img.height)
    new_w = max(1, int(round(img.width * scale)))
    new_h = max(1, int(round(img.height * scale)))

    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", target_size, (0, 0, 0, 0))
    offset_x = (tw - new_w) // 2
    offset_y = (th - new_h) // 2
    canvas.paste(resized, (offset_x, offset_y), resized)
    return canvas


def main():
    RAW_INPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "tool": "Gemini Image Generation + CAP Alpha Post-Processor",
        "canvas_size": f"{TARGET_SIZE[0]}x{TARGET_SIZE[1]}",
        "color_space": "sRGB 8-bit RGBA",
        "items": {}
    }

    processed_count = 0
    missing_list = []

    for series_id, title in SERIES_CATALOG:
        # Look for .png, .jpg, or .webp in raw_renders
        src_file = None
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            candidate = RAW_INPUT_DIR / f"{series_id}{ext}"
            if candidate.exists():
                src_file = candidate
                break

        out_file = OUTPUT_DIR / f"{series_id}.png"

        if src_file is None:
            missing_list.append(series_id)
            status = "pending_raw_file"
        else:
            with Image.open(src_file) as im:
                transparent_im = white_to_alpha_preserve_shadow(im)
                final_im = fit_to_canvas(transparent_im, TARGET_SIZE, PADDING_RATIO)
                final_im.save(out_file, format="PNG", optimize=True)
            processed_count += 1
            status = "ready"
            print(f"[OK] {series_id}.png ({TARGET_SIZE[0]}x{TARGET_SIZE[1]} RGBA)")

        manifest["items"][series_id] = {
            "title": title,
            "file": f"assets/catalog/renders/{series_id}.png",
            "status": status,
            "model": "Gemini Image Generation",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "resolution": [TARGET_SIZE[0], TARGET_SIZE[1]],
            "transparent_alpha": True,
            "seed": None
        }

    manifest_path = OUTPUT_DIR / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"\nSelesai: {processed_count}/{len(SERIES_CATALOG)} file diproses.")
    print(f"Manifest disimpan di: {manifest_path}")
    if missing_list:
        print(f"Belum ditemukan di {RAW_INPUT_DIR}: {', '.join(missing_list)}")


if __name__ == "__main__":
    main()
