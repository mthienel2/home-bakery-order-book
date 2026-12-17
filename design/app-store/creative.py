"""Universal creative asset (product page header + search results), Apple spec as of Dec 2026:
5244 x 2950 PNG, no alpha. Key art stays inside the art safe area 1402 x 962 at (1921, 660); the rest is background.
  python3 design/app-store/creative.py  ->  design/app-store/final/creative/universal-5244x2950.png
"""
import base64, pathlib, asyncio, random
from playwright.async_api import async_playwright
from PIL import Image

HERE = pathlib.Path(__file__).parent
RAW = HERE / "raw" / "iphone-6.9"
# name: (width, height, art safe area x, y, w, h)
SPECS = {
    "universal-5244x2950": (5244, 2950, 1921, 660, 1402, 962),
    "header-3840x1646": (3840, 1646, 1097, 493, 1646, 661),
    "search-results-3840x2560": (3840, 2560, 836, 765, 2168, 1030),
}
W = H = 0
SAFE = {}

def b64(p): return base64.b64encode(p.read_bytes()).decode()

def sprinkles():
    rnd = random.Random(7)
    colors = ["#F7A8C4", "#BDE8D6", "#FFE08A", "#F28DB2", "#FFFFFF"]
    out = []
    for _ in range(int(170 * W * H / (5244 * 2950))):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        # keep the safe area calm
        if SAFE["x"] - 120 < x < SAFE["x"] + SAFE["w"] + 120 and SAFE["y"] - 120 < y < SAFE["y"] + SAFE["h"] + 120:
            continue
        w, h, r = rnd.uniform(60, 110), rnd.uniform(18, 26), rnd.uniform(0, 180)
        out.append(f'<div class="s" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;'
                   f'background:{rnd.choice(colors)};transform:rotate({r:.0f}deg)"></div>')
    return "".join(out)

def phone(img, h, left, top, rot, z):
    w = h * 1320 / 2868
    bez = h * 0.018
    rad = h * 0.075
    return (f'<div style="position:absolute;left:{left}px;top:{top}px;z-index:{z};transform:rotate({rot}deg);'
            f'padding:{bez}px;background:#22161F;border-radius:{rad+bez}px;box-shadow:0 30px 70px rgba(58,35,64,.30)">'
            f'<img src="data:image/png;base64,{b64(RAW / img)}" style="display:block;width:{w}px;height:{h}px;border-radius:{rad}px"></div>')

def html_row():
    """Wide safe area (the header): five phones in a gentle fan, the $/hr reveal in the middle."""
    shots = ["08-request-deposit.png", "02-calendar.png", "10-reveal.png", "01-today.png", "04-order-detail.png"]
    ph = SAFE["h"] * 0.86
    pw = ph * 1320 / 2868
    step = (SAFE["w"] - pw * 1.3) / (len(shots) - 1)
    out = []
    for i, img in enumerate(shots):
        off = i - 2
        scale = 1 if off == 0 else (0.93 if abs(off) == 1 else 0.86)
        h = ph * scale
        left = SAFE["x"] + pw * 0.11 + i * step + (ph - h) * 0.23
        top = SAFE["y"] + (SAFE["h"] - h) / 2 - 8
        out.append(phone(img, h, left, top, off * 3, 5 - abs(off)))
    return f"""<!DOCTYPE html><html><head><style>
*{{margin:0}} body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;
background:radial-gradient(ellipse at 50% 45%,#FFF3F7 0%,#FFD9E7 45%,#F7B6CF 100%)}}
.s{{position:absolute;border-radius:20px;opacity:.85}}
</style></head><body>{sprinkles()}{"".join(out)}</body></html>"""

def html():
    if SAFE["w"] / SAFE["h"] > 2:
        return html_row()
    ph = min(SAFE["h"] * 0.89, SAFE["w"] / 1.55 * 2868 / 1320)  # three phones fit the safe area with bezel and tilt
    pw = ph * 1320 / 2868
    cx = SAFE["x"] + SAFE["w"] / 2
    top = SAFE["y"] + (SAFE["h"] - ph) / 2 - 10
    return f"""<!DOCTYPE html><html><head><style>
*{{margin:0}} body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;
background:radial-gradient(ellipse at 50% 45%,#FFF3F7 0%,#FFD9E7 45%,#F7B6CF 100%)}}
.s{{position:absolute;border-radius:20px;opacity:.85}}
</style></head><body>{sprinkles()}
{phone("02-calendar.png", ph*0.92, cx - pw*1.28, top + ph*0.05, -6, 1)}
{phone("01-today.png", ph*0.92, cx + pw*0.36, top + ph*0.05, 6, 1)}
{phone("10-reveal.png", ph, cx - pw/2 - 16, top, 0, 2)}
</body></html>"""

async def main():
    global W, H, SAFE
    out = HERE / "final" / "creative"; out.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        for name, (w, h, x, y, sw, sh) in SPECS.items():
            W, H, SAFE = w, h, dict(x=x, y=y, w=sw, h=sh)
            p = await b.new_page(viewport={"width": W, "height": H})
            await p.set_content(html()); await p.wait_for_timeout(200)
            await p.screenshot(path=str(out / "tmp.png"))
            await p.close()
            Image.open(out / "tmp.png").convert("RGB").save(out / f"{name}.png")
            (out / "tmp.png").unlink()
        await b.close()

asyncio.run(main())
