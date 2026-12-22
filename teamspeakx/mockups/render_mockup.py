#!/usr/bin/env python3
"""Render TeamSpeakX UI mockups (HTML -> PNG) and verify output."""
import pathlib
from playwright.sync_api import sync_playwright

HTML = pathlib.Path("/home/z/my-project/scripts/mockup_teamspeakx.html").read_text(encoding="utf-8")
OUT = pathlib.Path("/home/z/my-project/download/teamspeakx_preview")
OUT.mkdir(parents=True, exist_ok=True)

SCREENS = [
    ("screen-splash", "01_splash"),
    ("screen-conectar", "02_conexion_manual"),
    ("screen-canales", "03_canales_voz"),
    ("screen-chat", "04_chat"),
    ("screen-ajustes", "05_ajustes"),
    ("screen-detalle", "06_detalle_micro"),
]

def verify(p: pathlib.Path):
    from PIL import Image
    import numpy as np
    img = Image.open(p).convert("RGB")
    a = np.asarray(img)
    std = float(a.std())
    nonwhite = float((a.mean(axis=2) > 245).mean())
    print(f"{p.name}: {img.size[0]}x{img.size[1]}  std={std:.1f}  white_ratio={nonwhite:.2%}")
    assert img.size[0] > 300 and img.size[1] > 300, "too small"
    assert std > 10, "image looks blank/flat"
    return img.size

with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--force-color-profile=srgb"])
    page = browser.new_page(viewport={"width": 2830, "height": 1200}, device_scale_factor=2)
    page.set_content(HTML, wait_until="networkidle")
    page.wait_for_timeout(300)
    board = page.locator("#board")
    board.scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    ov = OUT / "teamspeakx_overview.png"
    board.screenshot(path=str(ov))
    print("overview done")
    for sid, name in SCREENS:
        loc = page.locator(f"#{sid}")
        loc.scroll_into_view_if_needed()
        page.wait_for_timeout(100)
        loc.screenshot(path=str(OUT / f"teamspeakx_{name}.png"))
        print(f"{name} done")
    browser.close()

print("--- verification ---")
for f in sorted(OUT.glob("*.png")):
    verify(f)
print("ALL OK")
