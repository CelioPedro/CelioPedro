# Builds the profile README's SVGs in the portfolio's visual language (celiopedro.is-a.dev).
# Text is converted to outlines (Satoshi, JetBrains Mono) so it looks the same everywhere; the header animates with
# CSS inside the SVG, which GitHub plays when it shows the file as an image.
#   python tools/build.py ../projeto-site
import base64, io, json, random, sys
from pathlib import Path
import cv2, numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

SITE = Path(sys.argv[1] if len(sys.argv) > 1 else "../projeto-site")
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
OUT.mkdir(exist_ok=True)
INK, CANVAS, MUTED = "#0b0b0b", "#ededed", "#a3a3a3"
num = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")


class Font:
    def __init__(self, path):
        self.f = TTFont(str(path))
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm
        self.adv = self.f["hmtx"]

    def glyph(self, ch):
        return self.cmap.get(ord(ch)) or self.cmap.get(ord("?"))

    def width(self, text, size, track=0.0):
        return sum(self.adv[self.glyph(c)][0] * size / self.upm + track * size for c in text) - track * size

    def d(self, text, x, y, size, track=0.0, anchor="start"):
        w = self.width(text, size, track)
        x -= w if anchor == "end" else w / 2 if anchor == "middle" else 0
        pen = SVGPathPen(self.gs, ntos=num)
        s = size / self.upm
        for c in text:
            g = self.glyph(c)
            self.gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
            x += self.adv[g][0] * s + track * size
        return pen.getCommands()


fonts = SITE / "public" / "fonts"
mono_dir = SITE / "node_modules" / "@fontsource" / "jetbrains-mono" / "files"
BLACK = Font(fonts / "Satoshi-Black.woff2")
MEDIUM = Font(fonts / "Satoshi-Medium.woff2")
MONO = Font(mono_dir / "jetbrains-mono-latin-500-normal.woff2")


def ticks(x, y, w, h, n=10, op=0.5):
    """the HUD corner crosses"""
    out = []
    for cx, cy in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):
        out.append(f"M{num(cx - n)} {num(cy)}H{num(cx + n)}M{num(cx)} {num(cy - n)}V{num(cy + n)}")
    return f'<path d="{"".join(out)}" stroke="{CANVAS}" stroke-opacity="{op}" fill="none"/>'


def brackets(x, y, w, h, n=7):
    """the selection brackets around a label"""
    d = (f"M{num(x + n)} {num(y)}H{num(x)}V{num(y + h)}H{num(x + n)}"
         f"M{num(x + w - n)} {num(y)}H{num(x + w)}V{num(y + h)}H{num(x + w - n)}")
    return f'<path d="{d}" stroke="{CANVAS}" stroke-width="1.5" fill="none"/>'


# ---------------------------------------------------------------------------------------------------------------- header
def header():
    W, H = 1280, 560
    # the bust: the portfolio's silhouette, vectorised
    a = cv2.imread(str(SITE / "public" / "stage" / "sil-alpha.png"), cv2.IMREAD_UNCHANGED)[:, :, 3]
    ph, pw = a.shape
    Hp = 520.0
    Wp = Hp * pw / ph
    X, Y = 835 - 0.55 * Wp, 70 - 0.051 * Hp
    cs, _ = cv2.findContours((a > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = cv2.approxPolyDP(max(cs, key=cv2.contourArea), 0.7, True)[:, 0, :]
    bust = "M" + "L".join(f"{num(X + px / pw * Wp)} {num(Y + py / ph * Hp)}" for px, py in c) + "Z"

    # the colour portrait the silhouette was cut from, placed with the same map the site uses
    img = cv2.imread(str(SITE / "public" / "stage" / "portrait.webp"))
    img = cv2.resize(img, (464, 576), interpolation=cv2.INTER_AREA)
    ok, jpg = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 74])
    photo = base64.b64encode(jpg.tobytes()).decode()
    ix, iy, iw, ih = X + 0.0675 * Wp, Y - 0.1959 * Hp, 0.995 * Wp, 1.242 * Hp

    # type
    name_size = 128
    name = BLACK.d("CÉLIO PEDRO", 58, 360, name_size, -0.012)
    nw = BLACK.width("CÉLIO PEDRO", name_size, -0.012)
    im = BLACK.d("I’M", 64, 238, 26, -0.01)
    tag = MEDIUM.d("I build full-stack products", 64, 446, 22, -0.018) + MEDIUM.d("with design-level detail.", 64, 474, 22, -0.018)
    logo = BLACK.d("CP.", 56, 78, 26, -0.02)
    url = MONO.d("CELIOPEDRO.IS-A.DEV", 1216, 77, 15, 0.05, "end")
    caption = MONO.d("[ 02 / CÉLIO PEDRO ]", 64, 400, 14, 0.04)
    tc = MONO.d("00:00:01:51", 64, 510, 15, 0.04)
    chap = MONO.d("02 / 08 — IDENTITY", 232, 510, 15, 0.04)
    loc = MONO.d("BRAZIL — REMOTE", 1216, 510, 15, 0.04, "end")

    # the three disciplines, a bracket stepping across them
    disc, bx, labels = [], 64, ["WEB APPS", "MOBILE", "UI/UX DESIGN"]
    pos = []
    for i, t in enumerate(labels):
        w = MONO.width(t, 15, 0.05)
        disc.append(MONO.d(t, bx, 127, 15, 0.05))
        pos.append((bx - 10, 110, w + 20, 23))
        bx += w + 44

    # glitch: horizontal bands of the scene jump sideways, showing the photo through the bust (two bursts a loop)
    T = 7.0
    bursts = [(25.0, 4), (79.0, 6)]  # start %, frames (each 0.5 % ≈ 35 ms)
    rnd = random.Random(26)
    bands, css = [], []
    edges = sorted({0, H, *[rnd.randint(60, 540) for _ in range(9)]})
    for i, (y0, y1) in enumerate(zip(edges, edges[1:])):
        if y1 - y0 < 14:
            continue
        frames = ["0%{opacity:0;transform:none}"]
        for start, n in bursts:
            for k in range(n):
                p = start + k * 0.5
                on = rnd.random() < 0.55
                dx = rnd.choice([-1, 1]) * rnd.randint(8, 46) if on else 0
                frames.append(f"{p:.2f}%{{opacity:{1 if on else 0};transform:translateX({dx}px)}}")
            frames.append(f"{start + n * 0.5:.2f}%{{opacity:0;transform:none}}")
        css.append(f"@keyframes b{i}{{{''.join(frames)}}}.b{i}{{animation:b{i} {T}s steps(1,end) infinite}}")
        bands.append((i, y0, y1))
    # one whole frame of the photo inside each burst
    flash = "".join(f"{s + 0.5:.2f}%{{opacity:1}}{s + 1.0:.2f}%{{opacity:0}}" for s, _ in bursts)
    css.append(f"@keyframes fl{{0%{{opacity:0}}{flash}}}.fl{{animation:fl {T}s steps(1,end) infinite}}")
    # the name jitters with the bursts
    jit = "".join(f"{s:.2f}%{{transform:translateX(-6px)}}{s + 0.5:.2f}%{{transform:translateX(5px)}}{s + 1.5:.2f}%{{transform:none}}" for s, _ in bursts)
    css.append(f"@keyframes nj{{0%{{transform:none}}{jit}}}.nj{{animation:nj {T}s steps(1,end) infinite}}")
    # the discipline bracket: 0–33 % web, 33–66 % mobile, 66–100 % ui/ux
    for i in range(3):
        a0, a1 = i * 100 / 3, (i + 1) * 100 / 3
        css.append(f"@keyframes d{i}{{0%{{opacity:{1 if i == 0 else 0}}}{a0:.2f}%{{opacity:1}}{a1:.2f}%{{opacity:0}}}}"
                   f".d{i}{{animation:d{i} 6s steps(1,end) infinite}}")
    css.append(f".dt{i}{{}}")
    # the progress line under the timecode
    css.append("@keyframes pr{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}.pr{transform-origin:64px 0;animation:pr 7s linear infinite}")
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}}")

    scene_clean = (f'<path d="{bust}" fill="#e6e6e6"/>'
                   f'<g class="nj"><path d="{name}" fill="{CANVAS}"/>'
                   f'<path d="{name}" fill="{INK}" clip-path="url(#bc)"/></g>')
    scene_glitch = (f'<rect width="{W}" height="{H}" fill="{INK}"/>{grid(W, H)}'
                    f'<path d="{bust}" fill="#e6e6e6"/>'
                    f'<g clip-path="url(#bc)"><use href="#ph" filter="url(#rgb)"/></g>'
                    f'<path d="{name}" fill="{CANVAS}"/>')
    band_svg = "".join(
        f'<clipPath id="k{i}"><rect y="{y0}" width="{W}" height="{y1 - y0}"/></clipPath>' for i, y0, y1 in bands)
    band_use = "".join(f'<g clip-path="url(#k{i})"><g class="b{i}"><use href="#sg"/></g></g>' for i, _, _ in bands)
    pos_svg = "".join(f'<g class="d{i}">{brackets(*p)}</g>' for i, p in enumerate(pos))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Célio Pedro — full-stack developer and UI/UX designer</title>
<style>{"".join(css)}</style>
<defs>
<clipPath id="bc"><path d="{bust}"/></clipPath>
<image id="ph" x="{num(ix)}" y="{num(iy)}" width="{num(iw)}" height="{num(ih)}" preserveAspectRatio="none" href="data:image/jpeg;base64,{photo}"/>
<filter id="rgb" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
<feColorMatrix in="SourceGraphic" values="1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0" result="r"/><feOffset in="r" dx="5" result="ro"/>
<feColorMatrix in="SourceGraphic" values="0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 1 0" result="g"/>
<feColorMatrix in="SourceGraphic" values="0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 1 0" result="b"/><feOffset in="b" dx="-5" result="bo"/>
<feBlend in="ro" in2="g" mode="screen" result="rg"/><feBlend in="rg" in2="bo" mode="screen"/>
</filter>
<g id="sg">{scene_glitch}</g>
{band_svg}
</defs>
<rect width="{W}" height="{H}" fill="{INK}"/>
{grid(W, H)}
<rect x="24.5" y="24.5" width="{W - 49}" height="{H - 49}" fill="none" stroke="{CANVAS}" stroke-opacity=".12"/>
{ticks(24.5, 24.5, W - 49, H - 49)}
{scene_clean}
<g class="fl"><use href="#sg"/></g>
{band_use}
<path d="{logo}" fill="{CANVAS}"/>
<path d="{"".join(disc)}" fill="{CANVAS}" fill-opacity=".72"/>
{pos_svg}
<path d="{url}" fill="{CANVAS}" fill-opacity=".72"/>
<path d="{im}" fill="{CANVAS}"/>
<g fill="none" stroke="{CANVAS}" stroke-opacity=".5">
<rect x="46.5" y="244.5" width="{num(nw + 26)}" height="132"/>
</g>
<g fill="{INK}" stroke="{CANVAS}">{"".join(f'<rect x="{num(px - 3)}" y="{num(py - 3)}" width="6" height="6"/>' for px, py in ((46.5, 244.5), (46.5 + nw + 26, 244.5), (46.5, 376.5), (46.5 + nw + 26, 376.5)))}</g>
<path d="{caption}" fill="{CANVAS}" fill-opacity=".55"/>
<path d="{tag}" fill="{CANVAS}"/>
<path d="{tc + chap}" fill="{CANVAS}" fill-opacity=".72"/>
<path d="{loc}" fill="{CANVAS}" fill-opacity=".72"/>
<rect x="64" y="523" width="{W - 128}" height="1" fill="{CANVAS}" fill-opacity=".18"/>
<rect class="pr" x="64" y="522" width="{W - 128}" height="3" fill="{CANVAS}"/>
</svg>'''
    (OUT / "header.svg").write_text(svg, encoding="utf-8")
    return len(svg)


def grid(W, H, step=96, x0=64):
    d = "".join(f"M{x} 25V{H - 25}" for x in range(x0, W - 24, step))
    return f'<path d="{d}" stroke="{CANVAS}" stroke-opacity=".045"/>'


# ---------------------------------------------------------------------------------------------------------- section strip
def strip(file, num_label, title, right, h=176):
    W = 1280
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{title.title()}">
<rect width="{W}" height="{h}" fill="{INK}"/>
{grid(W, h)}
<rect x="24.5" y="24.5" width="{W - 49}" height="{h - 49}" fill="none" stroke="{CANVAS}" stroke-opacity=".12"/>
{ticks(24.5, 24.5, W - 49, h - 49)}
<path d="{MONO.d(num_label, 64, 66, 15, 0.05)}" fill="{CANVAS}" fill-opacity=".55"/>
<path d="{BLACK.d(title, 60, h - 46, 52, -0.012)}" fill="{CANVAS}"/>
<path d="{MONO.d(right, 1216, h - 50, 15, 0.05, "end")}" fill="{CANVAS}" fill-opacity=".55"/>
</svg>'''
    (OUT / file).write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------------------------------------------------------- stack
def stack():
    icons = json.loads((HERE / "icons.json").read_text())
    W, cols, gap, m, top = 1280, 6, 16, 40, 40
    cell = (W - 2 * m - gap * (cols - 1)) / cols
    H = int(top + 2 * cell + gap + 40)
    T = 0.8 * len(icons)
    tiles, css = [], []
    for i, ic in enumerate(icons):
        x = m + (i % cols) * (cell + gap)
        y = top + (i // cols) * (cell + gap)
        n = f"{i + 1:02d}"
        s = 72 / 24
        name = BLACK.d(ic["name"], x + cell / 2, y + cell / 2 + 62, 22, -0.01, "middle")
        a0, a1 = i / len(icons) * 100, (i + 1) / len(icons) * 100
        css.append(f"@keyframes s{i}{{0%{{stroke-opacity:.22}}{a0:.2f}%{{stroke-opacity:.9}}{a1:.2f}%{{stroke-opacity:.22}}}}"
                   f".s{i}{{animation:s{i} {T}s steps(1,end) infinite}}"
                   f"@keyframes q{i}{{0%{{fill:{MUTED}}}{a0:.2f}%{{fill:{CANVAS}}}{a1:.2f}%{{fill:{MUTED}}}}}"
                   f".q{i}{{animation:q{i} {T}s steps(1,end) infinite}}")
        tiles.append(
            f'<rect x="{num(x + .75)}" y="{num(y + .75)}" width="{num(cell - 1.5)}" height="{num(cell - 1.5)}" fill="#121212" stroke="{CANVAS}" stroke-opacity=".22" stroke-width="1.5" class="s{i}"/>'
            f'<path d="{MONO.d(f"FIG. {n}", x + 14, y + 24, 11, 0.04)}" fill="{CANVAS}" fill-opacity=".42"/>'
            f'<path d="{MONO.d(f"T/{n}", x + cell - 14, y + cell - 12, 11, 0.04, "end")}" fill="{CANVAS}" fill-opacity=".42"/>'
            f'<rect x="{num(x + cell - 20)}" y="{num(y + 13)}" width="7" height="7" class="q{i}" fill="{MUTED}"/>'
            f'<path d="{ic["path"]}" fill="{CANVAS}" transform="translate({num(x + cell / 2 - 36)} {num(y + cell / 2 - 52)}) scale({s})"/>'
            f'<path d="{name}" fill="{CANVAS}"/>')
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Stack: {", ".join(i["name"] for i in icons)}">
<style>{"".join(css)}</style>
<rect width="{W}" height="{H}" fill="{INK}"/>
{"".join(tiles)}
</svg>'''
    (OUT / "stack.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    print("header", header(), "bytes")
    strip("work.svg", "04 / WORK", "SELECTED WORK", "FIG. 01–06")
    strip("stack-title.svg", "05 / STACK", "TOOLS I SHIP WITH", "T/01–12")
    strip("contact.svg", "08 / CONTACT", "LET’S BUILD SOMETHING", "BRAZIL — REMOTE")
    stack()
    for f in sorted(OUT.glob("*.svg")):
        print(f.name, f.stat().st_size)
