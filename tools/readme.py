# Writes README.md from the portfolio's Work section (index.html), so the profile and the site say the same thing.
#   python tools/readme.py ../projeto-site
import html, re, sys
from pathlib import Path

SITE = Path(sys.argv[1] if len(sys.argv) > 1 else "../projeto-site")
ROOT = Path(__file__).resolve().parent.parent
PORTFOLIO = "https://celiopedro.is-a.dev"
LINKEDIN = "https://www.linkedin.com/in/c%C3%A9lio-pedro-s%C3%A1-463268257/"

page = (SITE / "index.html").read_text(encoding="utf-8")
text = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

rows = []
for n, m in enumerate(re.finditer(r'<li class="wk-item" id="(\w+)".*?</li>', page, re.S), 1):
    slug, b = m.group(1), m.group(0)
    get = lambda p: re.search(p, b, re.S).group(1)
    title = text(get(r"<h3[^>]*>(.*?)</h3>"))
    kind = get(r"<dt>Type</dt><dd>(.*?)</dd>")
    note = text(re.search(r'<span class="wk-note">(.*?)</span>', kind).group(1))
    kind = text(re.sub(r'<span class="wk-note">.*?</span>', "", kind))
    stack = text(get(r"<dt>Stack</dt><dd>(.*?)</dd>")).replace(", ", " · ")
    desc = text(get(r'<p class="wk-desc"[^>]*>(.*?)</p>'))
    live = get(r'wk-cta" href="([^"]+)')
    src = re.search(r'wk-repo mono" href="([^"]+)', b)  # none: the card says "Private source"
    alt = html.unescape(get(r'class="wk-poster"[^>]*alt="([^"]+)"'))
    image = f'<a href="{live}"><img src="assets/work/{slug}.webp" width="100%" alt="{html.escape(alt)}"></a>'
    info = (f'<img src="assets/work/{slug}-logo.png" width="28" height="28" alt=""><br>\n'
            f'<sub><code>FIG. {n:02d}</code></sub>\n<h3>{html.escape(title)}</h3>\n'
            f'<sub>{html.escape(kind.upper())} · <b>{html.escape(note.upper())}</b></sub>\n'
            f'<p>{html.escape(desc)}</p>\n<sub>{html.escape(stack)}</sub>\n'
            f'<p><a href="{live}"><b>Visit live ↗︎</b></a> &nbsp;·&nbsp; ' + ('<sub>PRIVATE SOURCE</sub>' if not src else f'<a href="{src.group(1)}">Source</a>') + '</p>')
    # alternate the picture side, as the site does
    cells = (f'<td width="55%">{image}</td>\n<td width="45%">\n{info}\n</td>', f'<td width="45%">\n{info}\n</td>\n<td width="55%">{image}</td>')[(n - 1) % 2]
    rows.append(f"<tr>\n{cells}\n</tr>")

readme = f'''<a href="{PORTFOLIO}"><img src="assets/header.svg" width="100%" alt="I’m Célio Pedro: full-stack developer and UI/UX designer. I build full-stack products with design-level detail."></a>

<p align="center">
  <a href="{PORTFOLIO}"><b>Portfolio ↗︎</b></a> &nbsp;·&nbsp;
  <a href="{LINKEDIN}"><b>LinkedIn ↗︎</b></a> &nbsp;·&nbsp;
  <sub>WEB APPS &nbsp;/&nbsp; MOBILE &nbsp;/&nbsp; UI/UX DESIGN</sub>
</p>

<p align="center">Full-stack developer and UI/UX designer from Brazil, working remote. I take products from the interface down to the backend: React and TypeScript on the front, Java, Kotlin and Spring Boot behind it, PostgreSQL and Docker underneath, and Three.js and GSAP when a page should feel alive.</p>

<br>

<img src="assets/work.svg" width="100%" alt="Selected work">

<table>
{chr(10).join(rows)}
</table>

<br>

<img src="assets/stack-title.svg" width="100%" alt="Tools I ship with">
<img src="assets/stack.svg" width="100%" alt="Claude, Java, Spring Boot, TypeScript, React, Figma, Kotlin, Node.js, Three.js, GSAP, PostgreSQL, Docker">

<br>

<a href="{LINKEDIN}"><img src="assets/contact.svg" width="100%" alt="Let’s build something"></a>

<p align="center">
  Have a product in mind, or one that should feel better than it does?<br>
  <a href="{LINKEDIN}"><b>Message on LinkedIn ↗︎</b></a> &nbsp;·&nbsp; <a href="{PORTFOLIO}"><b>celiopedro.is-a.dev ↗︎</b></a>
</p>
'''
(ROOT / "README.md").write_text(readme, encoding="utf-8")
print(len(rows), "projects")
