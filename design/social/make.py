"""Faceless carousel posts for TikTok (photo mode) and Instagram, in the Crumblebake sprinkles style.

  python3 design/social/make.py   ->  design/social/out/<post>/<size>/NN.png + design/social/out/<post>/caption.txt

Sizes: tiktok 1080x1920 (9:16), instagram 1080x1350 (4:5). Text stays clear of TikTok's bottom caption area
and right-hand buttons. Numbers use the same math as the app and crumblebake.com/pricing-calculator.

Photos: put your own bake photos in design/social/photos/ and use a slide of kind "photo" with "src".
"""
import asyncio, base64, json, pathlib, random, sys
from playwright.async_api import async_playwright
from PIL import Image

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "design" / "app-store"))
import scene  # noqa: E402  (illustrated bakes)

FONTS = ROOT / "Crumb/Resources/Fonts"
INK, PINK, MINT, ON_MINT = "#3A2340", "#D6336C", "#CDEFE3", "#1E4D3B"

SIZES = {"tiktok": (1080, 1920), "instagram": (1080, 1350)}


def fonts():
    out = ""
    for w, n in [(600, "SemiBold"), (800, "ExtraBold"), (900, "Black")]:
        d = base64.b64encode((FONTS / f"Nunito-{n}.ttf").read_bytes()).decode()
        out += f"@font-face{{font-family:N;font-weight:{w};src:url(data:font/ttf;base64,{d})}}"
    return out


FONT_CSS = fonts()

ART = {
    "cake": (scene.cake_on_stand, 0.95, 420),
    "cupcake": (scene.cupcake, 1.25, 360),
    "loaf": (scene.loaf_on_board, 1.05, 220),
    "cookies": (scene.cookie_jar_stack, 1.3, 280),
    "box": (scene.bakery_box, 1.15, 380),
    "macarons": (scene.macaron_stack, 1.3, 320),
    "pie": (scene.pie, 1.2, 180),
}


def art_svg(name, w=560):
    fn, s, h = ART[name]
    s *= 0.72
    h = int(h * s) + 70
    return (f'<svg width="{w}" height="{h}" viewBox="{-w/2} {-h+40} {w} {h}" style="display:block;margin:0 auto">'
            f'<rect x="{-w/2}" y="0" width="{w}" height="40" rx="20" fill="{scene.WOOD}"/>'
            f'{scene.g(0, 0, s, fn())}</svg>')


def sprinkles(W, H, seed, dense=1.0):
    rnd = random.Random(seed)
    out = ""
    for _ in range(int(70 * dense * H / 1920)):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0, 180)
        c = rnd.choice(["#F7B6CF", "#9ED9C3", "#FFD66B", "#FFFFFF", "#F28DB2"])
        out += (f'<div style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:46px;height:13px;border-radius:7px;'
                f'background:{c};opacity:.75;transform:rotate({r:.0f}deg)"></div>')
    return out


def hl(text):
    """*word* -> highlighted pill"""
    parts = text.split("*")
    return "".join(f'<span class="hl">{p}</span>' if i % 2 else p for i, p in enumerate(parts))


def slide_body(s):
    k = s["kind"]
    if k == "hook":
        return (f'<div class="kicker">{s.get("kicker", "")}</div><h1 class="xl">{hl(s["text"])}</h1>'
                + (f'<p class="sub">{s["sub"]}</p>' if s.get("sub") else "")
                + (f'<div class="art">{art_svg(s["art"])}</div>' if s.get("art") else ""))
    if k == "text":
        return (f'<h1>{hl(s["text"])}</h1>' + (f'<p class="sub">{s["sub"]}</p>' if s.get("sub") else "")
                + (f'<div class="art">{art_svg(s["art"])}</div>' if s.get("art") else ""))
    if k == "receipt":
        rows = "".join(f'<div class="row{" total" if r[2:] and r[2] == "total" else ""}"><span>{r[0]}</span><span>{r[1]}</span></div>' for r in s["rows"])
        return (f'<h1>{hl(s["title"])}</h1><div class="receipt"><div class="rtitle">{s.get("rtitle", "")}</div>{rows}</div>'
                + (f'<p class="sub">{s["sub"]}</p>' if s.get("sub") else ""))
    if k == "stat":
        return (f'<p class="lead">{s["lead"]}</p><div class="stat {s.get("tone", "")}">{s["value"]}</div>'
                f'<p class="sub">{s.get("sub", "")}</p>')
    if k == "compare":
        a, b = s["a"], s["b"]
        return (f'<h1>{hl(s["title"])}</h1><div class="cmp"><div class="c now"><div class="cl">{a[0]}</div><div class="cv">{a[1]}</div><div class="cs">{a[2]}</div></div>'
                f'<div class="c new"><div class="cl">{b[0]}</div><div class="cv">{b[1]}</div><div class="cs">{b[2]}</div></div></div>'
                + (f'<p class="sub">{s["sub"]}</p>' if s.get("sub") else ""))
    if k == "list":
        return (f'<div class="num">{s["n"]}</div><h1>{hl(s["text"])}</h1><p class="sub">{s["sub"]}</p>')
    if k == "formula":
        return (f'<h1>{hl(s["title"])}</h1><div class="formula">{s["formula"]}</div><p class="sub">{s["sub"]}</p>')
    if k == "cta":
        return (f'<h1>{hl(s["text"])}</h1><div class="pillcta">{s["button"]}</div><p class="url">{s["sub"]}</p>'
                + (f'<div class="art">{art_svg(s["art"])}</div>' if s.get("art") else ""))
    if k == "grid":
        cells = "".join(f'<div class="cell">{art_svg(a, 300)}<div class="cap">{label}</div></div>' for a, label in s["items"])
        return (f'<h1 style="font-size:76px">{hl(s["text"])}</h1><div class="grid">{cells}</div>' + (f'<p class="sub center">{s["sub"]}</p>' if s.get("sub") else ""))
    if k == "phone":
        raw = ROOT / "design/app-store/raw/iphone-6.9" / s["screen"]
        img = base64.b64encode(raw.read_bytes()).decode()
        return (f'<h1>{hl(s["text"])}</h1>' + (f'<p class="sub">{s["sub"]}</p>' if s.get("sub") else "")
                + f'<div class="phone"><img src="data:image/png;base64,{img}"></div>')
    if k == "photo":
        src = HERE / "photos" / s["src"]
        img = base64.b64encode(src.read_bytes()).decode()
        return (f'<div class="photo" style="background-image:url(data:image/jpeg;base64,{img})"></div>'
                f'<div class="photocap"><h1>{hl(s["text"])}</h1></div>')
    raise ValueError(k)


def page(slide, i, n, W, H, seed):
    tall = H > 1500
    bg = {"pink": ("#E0528A", "#fff", "#FFE3EE"), "mint": (MINT, ON_MINT, PINK), "light": ("#FFF1F6", INK, PINK),
          "photo": ("#2A1A26", "#fff", "#FFB8D2")}["photo" if slide.get("photo") else slide.get("bg", "light")]
    photo_layer = ""
    if slide.get("photo"):
        img = base64.b64encode((HERE / "photos" / slide["photo"]).read_bytes()).decode()
        photo_layer = (f'<div style="position:absolute;inset:0;background:url(data:image/jpeg;base64,{img}) center/cover;z-index:0"></div>'
                       '<div style="position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(28,14,26,.78) 0%,'
                       'rgba(28,14,26,.62) 45%,rgba(28,14,26,.30) 75%,rgba(28,14,26,.12) 100%)"></div>')
    # TikTok's in-feed safe zone (1080x1920): keep clear of the top 240 px (tabs, search), the bottom 660 px
    # (caption, sound, search suggestions), 120 px each side, and the 180 px button column on the right from
    # y=840 down. One column that clears all of it: x 120..780, y 260..1240.
    pad_top = 260 if tall else 170
    pad_bottom = 680 if tall else 110
    pad_left = 120 if tall else 80
    pad_right = 300 if tall else 80
    zoom = 1.0 if tall else 1.1
    return f"""<!DOCTYPE html><html><head><style>{FONT_CSS}
*{{margin:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;background:{bg[0]};font-family:N;color:{bg[1]}}}
.content{{position:absolute;left:{pad_left}px;right:{pad_right}px;top:{pad_top}px;bottom:{pad_bottom}px;display:flex;flex-direction:column;justify-content:center;z-index:2}}
.inner{{zoom:{zoom};display:flex;flex-direction:column}}
h1{{font-weight:900;font-size:{92 if tall else 80}px;line-height:1.06;letter-spacing:-1.5px}}
h1.xl{{font-size:{100 if tall else 92}px}}
.hl{{color:{bg[2]}}}
.kicker{{font-weight:800;font-size:34px;letter-spacing:1px;text-transform:uppercase;opacity:.75;margin-bottom:22px}}
.sub{{font-weight:600;font-size:{44 if tall else 38}px;line-height:1.3;margin-top:30px;opacity:.9}}
.lead{{font-weight:800;font-size:50px;line-height:1.2}}
.stat{{font-weight:900;font-size:{196 if tall else 190}px;line-height:1;letter-spacing:-6px;margin:18px 0 4px;color:{PINK}}}
.stat.good{{color:#2E8B68}}
.art{{margin-top:{60 if tall else 30}px}}
.receipt{{background:#fff;color:{INK};border-radius:34px;padding:40px 44px;margin-top:40px;box-shadow:0 14px 40px rgba(58,35,64,.12)}}
.rtitle{{font-weight:900;font-size:36px;color:{PINK};margin-bottom:12px}}
.row{{display:flex;justify-content:space-between;font-weight:700;font-size:40px;padding:14px 0;border-bottom:3px dashed #F3D3DF}}
.row.total{{border-bottom:none;font-weight:900;font-size:48px;padding-top:22px}}
.cmp{{display:flex;gap:28px;margin-top:44px}}
.c{{flex:1;border-radius:34px;padding:36px 32px}}
.c.now{{background:#fff;color:{INK}}} .c.new{{background:{MINT};color:{ON_MINT}}}
.cl{{font-weight:800;font-size:34px}} .cv{{font-weight:900;font-size:96px;letter-spacing:-2px;margin:8px 0}} .cs{{font-weight:700;font-size:34px;opacity:.85}}
.num{{font-weight:900;font-size:180px;line-height:1;color:{bg[2]};margin-bottom:10px}}
.formula{{background:#fff;color:{INK};border-radius:34px;padding:40px 44px;margin-top:40px;font-weight:900;font-size:50px;line-height:1.35}}
.pillcta{{display:inline-block;align-self:flex-start;background:{"#fff" if slide.get("bg") == "pink" or slide.get("photo") else PINK};color:{PINK if slide.get("bg") == "pink" or slide.get("photo") else "#fff"};
  font-weight:900;font-size:40px;padding:26px 40px;border-radius:999px;margin-top:40px;white-space:nowrap}}
.url{{font-weight:800;font-size:32px;margin-top:22px;white-space:nowrap;opacity:.85}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:30px}}
.cell{{background:#fff;border-radius:30px;padding:16px 10px 14px;text-align:center;box-shadow:0 10px 30px rgba(58,35,64,.08)}}
.cell svg{{width:100%;height:{110 if tall else 120}px}}
.cap{{font-weight:900;font-size:32px;margin-top:8px;color:{INK}}}
.center{{text-align:center}}
.phone{{align-self:center;margin-top:36px;padding:12px;background:#22161F;border-radius:64px;box-shadow:0 24px 60px rgba(58,35,64,.25)}}
.phone img{{display:block;height:{470 if tall else 520}px;border-radius:44px}}
.photo{{position:absolute;inset:0;background-size:cover;background-position:center;z-index:1}}
.photocap{{position:absolute;left:0;right:0;bottom:{pad_bottom - 80}px;padding:0 {pad_right}px 0 90px;z-index:2}}
.photocap h1{{color:#fff;text-shadow:0 4px 30px rgba(0,0,0,.45)}}
.count{{position:absolute;top:{pad_top - 110}px;right:{pad_right}px;font-weight:800;font-size:30px;opacity:.6;z-index:2}}
.brand{{position:absolute;top:{pad_top - 110}px;left:80px;font-weight:900;font-size:32px;opacity:.85;z-index:2}}
h1,.sub,.lead{{ {"text-shadow:0 3px 24px rgba(0,0,0,.35)" if slide.get("photo") else ""} }}
</style></head><body>{photo_layer if slide.get("photo") else sprinkles(W, H, seed + i, 0.8 if slide.get("bg") != "pink" else 1.1)}
{'' if tall else '<div class="brand">Crumblebake</div>' + (f'<div class="count">{i}/{n}</div>' if n > 1 else '')}
<div class="content"><div class="inner">{slide_body(slide)}</div></div></body></html>"""


async def main(only=None):
    posts = json.loads((HERE / "posts.json").read_text())
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        for post in posts:
            if only and post["id"] not in only:
                continue
            base = HERE / "out" / post["id"]
            (base).mkdir(parents=True, exist_ok=True)
            tags = " ".join(post["hashtags"])
            for old in base.glob("caption*.txt"):
                old.unlink()
            (base / "caption-instagram.txt").write_text(post["caption"].strip() + "\n\n" + tags + "\n")
            (base / "caption-tiktok.txt").write_text(post.get("caption_tiktok", post["caption"]).strip() + "\n\n" + tags + "\n")
            for size, (W, H) in SIZES.items():
                d = base / size
                d.mkdir(exist_ok=True)
                for f in d.glob("*.png"):
                    f.unlink()
                p = await b.new_page(viewport={"width": W, "height": H})
                for i, s in enumerate(post["slides"], 1):
                    shown = {**s, **s.get(size, {})}   # per-platform overrides, e.g. no "link in bio" on TikTok
                    await p.set_content(page(shown, i, len(post["slides"]), W, H, sum(map(ord, post["id"]))))
                    await p.wait_for_timeout(120)
                    if size == "tiktok":
                        bad = await p.evaluate("""() => {
                          const out = [];
                          document.querySelectorAll('.content *').forEach(el => {
                            const r = el.getBoundingClientRect();
                            if (!r.width || !r.height) return;
                            const right = r.bottom > 840 ? 780 : 960;
                            if (r.top < 240 || r.bottom > 1260 || r.left < 120 || r.right > right)
                              out.push(el.className + ' ' + Math.round(r.left) + ',' + Math.round(r.top) + '-' + Math.round(r.right) + ',' + Math.round(r.bottom));
                          });
                          return out.slice(0, 3);
                        }""")
                        if bad:
                            print(f"  OUTSIDE SAFE ZONE {post['id']} slide {i}: {bad}")
                    tmp = d / "tmp.png"
                    await p.screenshot(path=str(tmp))
                    Image.open(tmp).convert("RGB").save(d / f"{i:02d}.png")
                    tmp.unlink()
                await p.close()
            print("wrote", post["id"])
        await b.close()

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or None))
