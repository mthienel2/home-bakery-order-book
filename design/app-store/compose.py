"""Frames the raw Simulator screens into App Store screenshots.

  python3 design/app-store/compose.py            # writes design/app-store/final/<device>/NN-*.png

Raw screens come from scripts/capture-store-shots.sh. Sizes are Apple's required ones:
iPhone 6.9" 1320x2868, iPad 13" 2064x2752.
"""
import base64, pathlib, asyncio
from playwright.async_api import async_playwright

HERE = pathlib.Path(__file__).parent
FONTS = HERE.parent.parent / "Crumb/Resources/Fonts"

# (raw screen, headline with *accent*, subline, background style)
SLIDES = [
    ("10-reveal", "See what you *really* earn per hour", "Price any bake in a minute. Crumblebake shows the price that pays you.", "pink"),
    ("01-today", "Your whole bake week *at a glance*", "Today’s pickups, balances owed and what’s selling best.", "light"),
    ("08-request-deposit", "Get deposits *paid faster*", "Send a request with Venmo and Cash App links, amount filled in.", "light"),
    ("02-calendar", "Never *double-book* a Saturday", "Set how many orders you take a day and a week. Full days show up.", "light"),
    ("04-order-detail", "Every order, *start to pickup*", "Flavors, design notes, allergens, deposit and balance in one place.", "light"),
    ("06-product", "Prices that *pay for your time*", "Ingredients, packaging, labor and profit, worked out for every size.", "mint"),
]
IPAD_SLIDES = [
    ("04-order-detail", "Made for *iPad*, too", "Your orders and every detail side by side.", "pink"),
    ("01-today", "Your whole bake week *at a glance*", "Today’s pickups, balances owed and what’s selling best.", "light"),
    ("08-request-deposit", "Get deposits *paid faster*", "Send a request with Venmo and Cash App links, amount filled in.", "light"),
    ("02-calendar", "Never *double-book* a Saturday", "Set how many orders you take a day and a week.", "light"),
    ("06-product", "Prices that *pay for your time*", "Ingredients, packaging, labor and profit, worked out for every size.", "mint"),
]

DEVICES = {
    # canvas, screen scale, screen top, bezel, corner radius (canvas px), headline size, sub size
    "iphone-6.9": dict(w=1320, h=2868, scale=0.70, top=600, bezel=26, radius=112, h1=116, sub=48, pad=90),
    "ipad-13": dict(w=2064, h=2752, scale=0.72, top=560, bezel=30, radius=60, h1=124, sub=54, pad=180),
}

BG = {
    "pink": ("linear-gradient(170deg,#D6336C 0%,#E8578A 100%)", "#FFFFFF", "#FFE3EE", "#FFFFFF"),
    "light": ("linear-gradient(170deg,#FFE1EC 0%,#FFF8FA 70%)", "#3A2340", "#D6336C", "#6E5675"),
    "mint": ("linear-gradient(170deg,#CDEFE3 0%,#F2FBF7 75%)", "#1E4D3B", "#D6336C", "#2F6B53"),
}


def font_face():
    faces = []
    for weight, name in [(400, "Regular"), (600, "SemiBold"), (700, "Bold"), (800, "ExtraBold"), (900, "Black")]:
        data = base64.b64encode((FONTS / f"Nunito-{name}.ttf").read_bytes()).decode()
        faces.append(f"@font-face{{font-family:N;font-weight:{weight};src:url(data:font/ttf;base64,{data})}}")
    return "".join(faces)


def html(device, raw, headline, sub, style):
    d = DEVICES[device]
    bg, ink, accent, subc = BG[style]
    img = base64.b64encode((HERE / "raw" / device / f"{raw}.png").read_bytes()).decode()
    parts = headline.split("*")
    h = "".join(f'<span style="color:{accent}">{p}</span>' if i % 2 else p for i, p in enumerate(parts))
    h = h.replace("double-book", '<span style="white-space:nowrap">double-book</span>')
    sw, sh = int(d["w"] * d["scale"]), int((2868 if device.startswith("iphone") else 2752) * d["scale"])
    frame_w = sw + 2 * d["bezel"]
    return f"""<!DOCTYPE html><html><head><style>{font_face()}
*{{margin:0;box-sizing:border-box}}
body{{width:{d['w']}px;height:{d['h']}px;overflow:hidden;background:{bg};font-family:N;position:relative}}
.dots{{position:absolute;border-radius:50%;background:rgba(255,255,255,.16)}}
.text{{position:absolute;left:{d['pad']}px;right:{d['pad']}px;top:{int(d['h1']*1.25)}px;text-align:center}}
h1{{text-wrap:balance;font-weight:900;font-size:{d['h1']}px;line-height:1.08;color:{ink};letter-spacing:-1px}}
p{{text-wrap:balance;margin-top:{int(d['sub']*0.7)}px;font-weight:600;font-size:{d['sub']}px;line-height:1.3;color:{subc}}}
.frame{{position:absolute;left:{(d['w']-frame_w)//2}px;top:{d['top']}px;width:{frame_w}px;padding:{d['bezel']}px;
  background:#22161F;border-radius:{d['radius']+d['bezel']}px;box-shadow:0 40px 90px rgba(58,35,64,.28),0 0 0 3px rgba(255,255,255,.35) inset}}
.frame img{{display:block;width:{sw}px;height:{sh}px;border-radius:{d['radius']}px}}
</style></head><body>
<div class="dots" style="width:{d['w']*0.7}px;height:{d['w']*0.7}px;left:-{d['w']*0.25}px;top:{d['h']*0.55}px;opacity:{1 if style=='pink' else .7}"></div>
<div class="dots" style="width:{d['w']*0.45}px;height:{d['w']*0.45}px;right:-{d['w']*0.15}px;top:{d['h']*0.18}px;opacity:{1 if style=='pink' else .7}"></div>
<div class="text"><h1>{h}</h1><p>{sub}</p></div>
<div class="frame"><img src="data:image/png;base64,{img}"></div>
</body></html>"""


async def main():
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        for device, slides in [("iphone-6.9", SLIDES), ("ipad-13", IPAD_SLIDES)]:
            d = DEVICES[device]
            out = HERE / "final" / device
            out.mkdir(parents=True, exist_ok=True)
            page = await browser.new_page(viewport={"width": d["w"], "height": d["h"]})
            for i, (raw, headline, sub, style) in enumerate(slides, 1):
                await page.set_content(html(device, raw, headline, sub, style))
                await page.wait_for_timeout(150)
                await page.screenshot(path=str(out / f"{i:02d}-{raw}.png"))
                print("wrote", out / f"{i:02d}-{raw}.png")
            await page.close()
        await browser.close()

asyncio.run(main())
