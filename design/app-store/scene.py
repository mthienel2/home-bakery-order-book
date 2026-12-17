"""Illustrated bakery countertop for the App Store header and search results creative assets.

  python3 design/app-store/scene.py   ->  design/app-store/final/creative/{header,search-results}-*.png

Apple spec (Dec 2026): header 3840x1646 PNG, art safe area 1646x661 at (1097, 493);
search results 3840x2560, safe area 2168x1030 at (836, 765). No alpha, no pricing, URLs or logos of others.
"""
import base64, pathlib, asyncio, random
from playwright.async_api import async_playwright
from PIL import Image

HERE = pathlib.Path(__file__).parent
FONTS = HERE.parent.parent / "Crumb/Resources/Fonts"
RAW = HERE / "raw" / "iphone-6.9"

INK = "#3A2340"
PINK = "#E05A8A"
PINK_D = "#C2416F"
PINK_L = "#F7B6CF"
PINK_XL = "#FDE3EC"
MINT = "#9ED9C3"
MINT_D = "#6FBFA3"
MINT_L = "#D3F0E4"
CREAM = "#FFF6EC"
YELLOW = "#FFD66B"
BROWN = "#B9773E"
BROWN_D = "#8A5226"
BROWN_L = "#E3B07A"
WOOD = "#E7C29A"
WOOD_D = "#D2A475"
SHADOW = "rgba(58,35,64,.12)"


def g(x, y, s, body):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})">{body}</g>'


def shadow(w, x=0):
    return f'<ellipse cx="{x}" cy="0" rx="{w/2}" ry="{w*0.07}" fill="{SHADOW}"/>'


# Every item is drawn with its base centred at (0, 0), growing upwards (negative y). Units ~ px at scale 1.

def cake_on_stand():
    drips = "".join(f'<path d="M{x} -300 q0 {d} 12 {d} q12 0 12 -{d} z" fill="{CREAM}"/>' for x, d in
                    [(-150, 46), (-112, 70), (-74, 40), (-36, 82), (2, 54), (40, 74), (78, 44), (116, 64)])
    sprinkles = "".join(
        f'<rect x="{x}" y="{y}" width="16" height="5" rx="2.5" fill="{c}" transform="rotate({r} {x+8} {y+2})"/>'
        for x, y, c, r in [(-120, -232, MINT_D, 30), (-60, -196, YELLOW, -20), (10, -230, "#fff", 60),
                           (70, -200, MINT_D, -40), (120, -236, YELLOW, 15), (-20, -150, "#fff", -60),
                           (-100, -130, YELLOW, 45), (50, -140, MINT_D, 10), (110, -120, "#fff", -30),
                           (-140, -170, "#fff", 70)])
    berries = "".join(f'<circle cx="{x}" cy="{y}" r="17" fill="{c}"/><circle cx="{x-5}" cy="{y-6}" r="4" fill="rgba(255,255,255,.55)"/>'
                      for x, y, c in [(-70, -318, "#D9345F"), (-30, -326, "#7C4DA8"), (12, -318, "#D9345F"),
                                      (52, -326, "#D9345F"), (90, -316, "#7C4DA8")])
    return f"""{shadow(330)}
    <rect x="-30" y="-78" width="60" height="70" fill="{MINT_L}"/>
    <ellipse cx="0" cy="-8" rx="110" ry="18" fill="{MINT}"/>
    <ellipse cx="0" cy="-84" rx="200" ry="26" fill="{MINT}"/>
    <ellipse cx="0" cy="-92" rx="200" ry="24" fill="{MINT_L}"/>
    <rect x="-170" y="-300" width="340" height="210" rx="22" fill="{PINK_L}"/>
    <rect x="-170" y="-196" width="340" height="26" fill="{CREAM}"/>
    <rect x="-170" y="-196" width="340" height="7" fill="rgba(194,65,111,.18)"/>
    {sprinkles}
    <rect x="-176" y="-312" width="352" height="34" rx="17" fill="{CREAM}"/>
    {drips}{berries}"""


def cupcake(frost=PINK_L, wrap=MINT, cherry=True):
    stripes = "".join(f'<line x1="{x}" y1="-118" x2="{x*0.78:.0f}" y2="-4" stroke="rgba(255,255,255,.55)" stroke-width="6"/>' for x in (-48, -24, 0, 24, 48))
    top = f'<circle cx="6" cy="-262" r="15" fill="#D9345F"/><path d="M10 -276 q8 -26 26 -32" stroke="{BROWN_D}" stroke-width="5" fill="none" stroke-linecap="round"/>' if cherry else ""
    return f"""{shadow(130)}
    <path d="M-66 -120 L66 -120 L52 0 L-52 0 Z" fill="{wrap}"/>{stripes}
    <ellipse cx="0" cy="-128" rx="76" ry="26" fill="{frost}"/>
    <ellipse cx="0" cy="-166" rx="62" ry="28" fill="{frost}"/>
    <ellipse cx="0" cy="-202" rx="44" ry="26" fill="{frost}"/>
    <ellipse cx="0" cy="-232" rx="24" ry="20" fill="{frost}"/>
    <ellipse cx="-22" cy="-176" rx="14" ry="7" fill="rgba(255,255,255,.45)"/>{top}"""


def loaf_on_board():
    scores = "".join(f'<path d="M{x} -58 q22 -30 56 -40" stroke="{BROWN_L}" stroke-width="10" fill="none" stroke-linecap="round"/>' for x in (-100, -36, 28))
    return f"""{shadow(380)}
    <rect x="-190" y="-26" width="380" height="26" rx="13" fill="{WOOD_D}"/>
    <rect x="160" y="-22" width="70" height="18" rx="9" fill="{WOOD_D}"/>
    <path d="M-170 -26 C-170 -150 170 -150 170 -26 Z" fill="{BROWN}"/>
    <path d="M-150 -40 C-140 -118 120 -128 150 -60" stroke="{BROWN_D}" stroke-width="6" fill="none" opacity=".35"/>
    {scores}
    <ellipse cx="-60" cy="-100" rx="30" ry="9" fill="rgba(255,255,255,.18)"/>"""


def cookie_jar_stack():
    cookies = ""
    for i in range(5):
        y = -30 - i * 34
        chips = "".join(f'<circle cx="{cx}" cy="{y + cy}" r="7" fill="{BROWN_D}"/>' for cx, cy in [(-50, -4), (-10, 4), (30, -6), (62, 2)][i % 2::1][:3])
        cookies += f'<ellipse cx="{(i % 2) * 8 - 4}" cy="{y}" rx="92" ry="22" fill="{BROWN_L}"/><ellipse cx="{(i % 2) * 8 - 4}" cy="{y - 6}" rx="88" ry="16" fill="#EFC48F"/>{chips}'
    return f"""{shadow(220)}
    <ellipse cx="0" cy="-8" rx="110" ry="16" fill="#fff"/>{cookies}"""


def macaron_stack():
    colors = [(PINK_L, PINK), (MINT, MINT_D), (YELLOW, "#E8B840"), (PINK_L, PINK)]
    out = shadow(150)
    for i, (c, d) in enumerate(colors):
        y = -i * 52
        out += (f'<rect x="-60" y="{y-46}" width="120" height="20" rx="10" fill="{c}"/>'
                f'<rect x="-54" y="{y-30}" width="108" height="10" rx="5" fill="{CREAM}"/>'
                f'<rect x="-60" y="{y-22}" width="120" height="20" rx="10" fill="{c}"/>'
                f'<rect x="-60" y="{y-8}" width="120" height="6" rx="3" fill="{d}" opacity=".45"/>')
    return out


def pie():
    lattice = "".join(f'<rect x="{x}" y="-104" width="22" height="30" rx="6" fill="{BROWN_L}"/>' for x in (-120, -70, -20, 30, 80))
    return f"""{shadow(300)}
    <path d="M-150 -70 L150 -70 L124 0 L-124 0 Z" fill="{PINK}"/>
    <path d="M-150 -70 L150 -70 L144 -54 L-144 -54 Z" fill="{PINK_D}" opacity=".5"/>
    <ellipse cx="0" cy="-78" rx="156" ry="30" fill="#EFC48F"/>
    <ellipse cx="0" cy="-86" rx="140" ry="22" fill="#B23A55"/>
    {lattice}
    <rect x="-140" y="-94" width="280" height="16" rx="8" fill="{BROWN_L}"/>"""


def bakery_box(ticket=True):
    t = (f'<g transform="rotate(-6 70 -200)"><rect x="20" y="-250" width="110" height="140" rx="8" fill="#fff"/>'
         f'<rect x="38" y="-226" width="74" height="10" rx="5" fill="{PINK}"/>'
         f'<rect x="38" y="-202" width="58" height="8" rx="4" fill="#D9CCD6"/>'
         f'<rect x="38" y="-184" width="66" height="8" rx="4" fill="#D9CCD6"/>'
         f'<rect x="38" y="-158" width="40" height="18" rx="9" fill="{MINT}"/>'
         f'<rect x="58" y="-260" width="34" height="16" rx="4" fill="{YELLOW}" opacity=".9"/></g>') if ticket else ""
    return f"""{shadow(330)}
    <rect x="-150" y="-230" width="300" height="230" rx="14" fill="{PINK}"/>
    <path d="M-150 -230 L150 -230 L170 -262 L-130 -262 Z" fill="{PINK_D}"/>
    <rect x="-22" y="-262" width="44" height="262" fill="#fff" opacity=".95"/>
    <path d="M0 -262 C-70 -330 -110 -270 -40 -258 Z" fill="#fff"/>
    <path d="M0 -262 C70 -330 110 -270 40 -258 Z" fill="#fff"/>
    <circle cx="0" cy="-262" r="16" fill="#F3E6EC"/>
    {t}"""


def plant():
    leaves = "".join(f'<path d="M0 -90 C{dx} {dy} {dx2} {dy2} 0 -90 Z" fill="{c}"/>' for dx, dy, dx2, dy2, c in [
        (-90, -200, -20, -230, MINT_D), (90, -210, 20, -240, MINT), (-40, -260, 30, -270, MINT_D), (-110, -140, -60, -120, MINT), (110, -150, 60, -120, MINT_D)])
    return f"""{shadow(120)}{leaves}<path d="M-50 -90 L50 -90 L40 0 L-40 0 Z" fill="{PINK_L}"/><rect x="-56" y="-100" width="112" height="18" rx="9" fill="{PINK}"/>"""


def b64(p):
    return base64.b64encode(p.read_bytes()).decode()


def phone(img, h, cx, bottom):
    w = h * 1320 / 2868
    bez, rad = h * 0.018, h * 0.075
    return (f'<div style="position:absolute;left:{cx - w/2 - bez:.0f}px;top:{bottom - h - 2*bez:.0f}px;padding:{bez:.1f}px;'
            f'background:#22161F;border-radius:{rad+bez:.0f}px;box-shadow:0 40px 80px rgba(58,35,64,.28)">'
            f'<img src="data:image/png;base64,{b64(RAW / img)}" style="display:block;width:{w:.0f}px;height:{h:.0f}px;border-radius:{rad:.0f}px"></div>')


def wall_and_counter(W, H, counter_y):
    rnd = random.Random(3)
    confetti = "".join(
        f'<rect x="{rnd.uniform(0, W):.0f}" y="{rnd.uniform(0, counter_y - 80):.0f}" width="44" height="12" rx="6" '
        f'fill="{rnd.choice([PINK_L, MINT, YELLOW, "#fff"])}" opacity=".55" '
        f'transform="rotate({rnd.uniform(0, 180):.0f} {0} {0})"/>' for _ in range(int(W * counter_y / 60000)))
    # rotate each piece around its own centre
    confetti = ""
    for _ in range(int(W * counter_y / 60000)):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, counter_y - 90), rnd.uniform(0, 180)
        confetti += (f'<rect x="{x:.0f}" y="{y:.0f}" width="44" height="12" rx="6" fill="{rnd.choice([PINK_L, MINT, YELLOW, "#fff"])}" '
                     f'opacity=".5" transform="rotate({r:.0f} {x+22:.0f} {y+6:.0f})"/>')
    doors = "".join(f'<rect x="{x}" y="{counter_y + 110}" width="{W/6 - 60:.0f}" height="{H}" rx="28" fill="none" stroke="{PINK_L}" stroke-width="10" opacity=".7"/>'
                    f'<rect x="{x + W/12 - 80:.0f}" y="{counter_y + 170}" width="160" height="18" rx="9" fill="{PINK_L}"/>'
                    for x in [i * W / 6 + 30 for i in range(6)])
    return f"""<rect width="{W}" height="{H}" fill="{PINK_XL}"/>
    <rect width="{W}" height="{counter_y}" fill="url(#wall)"/>{confetti}
    <rect x="0" y="{counter_y}" width="{W}" height="{H - counter_y}" fill="#FBD3E1"/>{doors}
    <rect x="0" y="{counter_y - 10}" width="{W}" height="78" fill="{WOOD}"/>
    <rect x="0" y="{counter_y + 52}" width="{W}" height="16" fill="{WOOD_D}"/>"""


DEFS = f"""<defs><linearGradient id="wall" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#FFF7FA"/><stop offset="1" stop-color="#FDE6EE"/></linearGradient></defs>"""


def font_face():
    data = base64.b64encode((FONTS / "Nunito-Black.ttf").read_bytes()).decode()
    return f"@font-face{{font-family:N;font-weight:900;src:url(data:font/ttf;base64,{data})}}"


def page(W, H, svg_body, overlay=""):
    return f"""<!DOCTYPE html><html><head><style>{font_face()}*{{margin:0}}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative}}
    h1{{font-family:N;font-weight:900;color:{INK};letter-spacing:-2px;line-height:1.04}} h1 span{{color:{PINK}}}</style></head><body>
    <svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="position:absolute;inset:0">{DEFS}{svg_body}</svg>{overlay}</body></html>"""


def header():
    W, H = 3840, 1646
    sx, sy, sw, sh = 1097, 493, 1646, 661
    base = sy + sh - 120          # counter surface where the bakes sit
    cx = sx + sw / 2
    items = [
        (cx - 720, plant(), 0.9),
        (cx - 545, cookie_jar_stack(), 1.0),
        (cx - 330, cupcake(PINK_L, MINT), 1.0),
        (cx - 30, cake_on_stand(), 1.25),
        (cx + 300, bakery_box(), 0.95),
        (cx + 500, macaron_stack(), 0.9),
        (cx + 680, loaf_on_board(), 0.68),
    ]
    body = wall_and_counter(W, H, base + 10) + "".join(g(x, base, s, svg) for x, svg, s in items)
    return W, H, page(W, H, body)


def search():
    W, H = 3840, 2560
    sx, sy, sw, sh = 836, 765, 2168, 1030
    base = sy + sh - 70
    phone_h = 930
    phone_cx = sx + sw - 640
    items = [
        (sx + 170, cupcake(PINK_L, MINT), 1.15),
        (sx + 470, loaf_on_board(), 0.85),
        (sx + 820, macaron_stack(), 1.0),
        (phone_cx + 420, cake_on_stand(), 0.88),
    ]
    body = wall_and_counter(W, H, base + 10) + "".join(g(x, base, s, svg) for x, svg, s in items)
    text = (f'<h1 style="position:absolute;left:{sx + 40}px;top:{sy + 40}px;width:1180px;font-size:134px">'
            f'Know what every<br>bake <span>pays you</span></h1>')
    return W, H, page(W, H, body, text + phone("10-reveal.png", phone_h, phone_cx, base + 30))


async def main():
    out = HERE / "final" / "creative"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        for name, fn in [("header-3840x1646", header), ("search-results-3840x2560", search)]:
            W, H, html = fn()
            p = await b.new_page(viewport={"width": W, "height": H})
            await p.set_content(html)
            await p.wait_for_timeout(200)
            await p.screenshot(path=str(out / "tmp.png"))
            await p.close()
            Image.open(out / "tmp.png").convert("RGB").save(out / f"{name}.png")
            (out / "tmp.png").unlink()
            print("wrote", name)
        await b.close()

if __name__ == "__main__":
    asyncio.run(main())
