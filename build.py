"""Builds the animated SVGs for the GitHub profile README.

Design system (ahmedmechrir.me): #0C0C0C ground, #FFFFFF ink, #0F33FF signal,
#282828 dim, Montserrat 500-900. Fonts are subset per file through the Google
Fonts `text=` API and embedded, because SVG served as an <img> cannot load
web fonts. Every animation uses transform/opacity/fill only and stops under
prefers-reduced-motion, where every element rests in its final, visible state.

Usage: python3 build.py [path/to/photo.png]
"""
import base64, io, re, sys, urllib.parse, urllib.request
from html import escape
from pathlib import Path

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

TOKENS = """
  :root, svg { --ground:#0C0C0C; --ink:#FFFFFF; --signal:#0F33FF; --dim:#282828;
    --line:#1C1C1C; --muted:#A3A3A3; --font:'Montserrat',Arial,Helvetica,sans-serif;
    --ease:cubic-bezier(.2,.7,.2,1); }
  .ground{fill:var(--ground)} .ink{fill:var(--ink)} .signal{fill:var(--signal)}
  .muted{fill:var(--muted)} .t{font-family:var(--font)}
"""
REDUCED = """
  @media (prefers-reduced-motion: reduce){ *{animation:none !important} }
"""
_font_cache = {}


def font_faces(svg_text, weights):
    """Embed Montserrat subset to exactly the characters this SVG draws."""
    raw = "".join(re.sub(r"<[^>]+>", "", m.group(1))
                  for m in re.finditer(r"<text[^>]*>(.*?)</text>", svg_text, re.S))
    chars = "".join(sorted(set(__import__("html").unescape(raw)) - {" ", "\n"}))
    out = []
    for w in weights:
        key = (w, chars)
        if key not in _font_cache:
            url = ("https://fonts.googleapis.com/css2?family=Montserrat:wght@%d&text=%s"
                   % (w, urllib.parse.quote(chars)))
            css = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA})).read().decode()
            src = re.search(r"url\((https://[^)]+)\)", css).group(1)
            data = urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": UA})).read()
            _font_cache[key] = base64.b64encode(data).decode()
        out.append("@font-face{font-family:'Montserrat';font-weight:%d;"
                   "src:url(data:font/woff2;base64,%s) format('woff2');}" % (w, _font_cache[key]))
    return "\n".join(out)


def svg(name, w, h, body, css, weights, title):
    probe = body
    faces = font_faces(probe, weights)
    doc = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title>
<style>
{faces}
{TOKENS}
{css}
{REDUCED}
</style>
{body}
</svg>
"""
    (OUT / name).write_text(doc)
    print(f"{name}: {len(doc)//1024} KB")


def arrow(x, y, s=1.0, cls="ink"):
    """Right arrow drawn as a path (no glyph dependency)."""
    return (f'<path class="{cls}" transform="translate({x} {y}) scale({s})" '
            'd="M0 4.2h9.2L6 1 7.1 0 12 5l-4.9 5L6 9l3.2-3.2H0z"/>')


# ---------------------------------------------------------------- hero
def photo_data_uri(path):
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    im = im.crop((0, 0, im.width, int(im.width * 1.32)))
    im = im.resize((330, int(330 * 1.32)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=82, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def hero(photo):
    W, H = 900, 440
    img = ""
    if photo:
        img = f"""
  <g class="photo">
    <image href="{photo_data_uri(photo)}" x="566" y="18" width="330" height="436" mask="url(#fade)"/>
  </g>"""
    body = f"""
<defs>
  <linearGradient id="fadeY" x1="0" y1="0" x2="0" y2="1">
    <stop offset=".62" stop-color="#fff"/><stop offset=".97" stop-color="#000"/>
  </linearGradient>
  <linearGradient id="fadeX" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#000"/><stop offset=".22" stop-color="#fff"/>
  </linearGradient>
  <mask id="fade" maskUnits="userSpaceOnUse" x="566" y="0" width="334" height="{H}">
    <rect x="566" y="0" width="334" height="{H}" fill="url(#fadeY)"/>
  </mask>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#card)">
  <rect class="ground" width="{W}" height="{H}"/>
  {img}

  <!-- chrome -->
  <text class="t ink mark" x="40" y="52" font-size="18" font-weight="800">AH</text>
  <g class="lang">
    <rect x="300" y="32" width="120" height="28" rx="4" fill="none" stroke="#3A3A3A"/>
    <rect x="304" y="36" width="36" height="20" rx="3" class="signal"/>
    <text class="t ink" x="322" y="50" font-size="10" font-weight="700" text-anchor="middle">EN</text>
    <text class="t ink" x="360" y="50" font-size="10" font-weight="700" text-anchor="middle">FR</text>
    <text class="t ink" x="398" y="50" font-size="10" font-weight="700" text-anchor="middle">AR</text>
  </g>

  <!-- floating geometry, as on the site -->
  <circle class="float f1" cx="318" cy="92" r="7" fill="none" stroke="#0F33FF" stroke-width="2"/>
  <rect class="float f2 signal" x="520" y="300" width="8" height="8"/>
  <circle class="float f3 signal" cx="22" cy="196" r="3"/>
  <path class="float f4" d="M846 64h20v20" fill="none" stroke="#0F33FF" stroke-width="2"/>

  <!-- headline -->
  <text class="t rise r1" x="40" y="176" font-size="64" font-weight="900"><tspan class="signal">Hello</tspan><tspan class="ink">, I'm</tspan></text>
  <text class="t ink rise r2" x="40" y="246" font-size="64" font-weight="900">Ahmed Mechrir</text>

  <text class="t ink rise r3" font-size="14" font-weight="500">
    <tspan x="40" y="296">I'm a software engineer who lives at the intersection of</tspan>
    <tspan x="40" y="318">code and creativity, turning ideas into dynamic, animated</tspan>
    <tspan x="40" y="340">and intuitive digital experiences.</tspan>
  </text>

  <g class="rise r4">
    <rect class="signal cta" x="40" y="366" width="212" height="40" rx="4"/>
    <text class="t ink" x="60" y="390" font-size="11" font-weight="700" letter-spacing="1.4">AHMEDMECHRIR.ME</text>
    {arrow(222, 381, 1.05)}
  </g>
  <text class="t muted rise r5" x="272" y="390" font-size="11" font-weight="700" letter-spacing="1.4">UI/UX   DEV   COLLABORATION</text>
</g>
<rect width="{W - 1}" height="{H - 1}" x=".5" y=".5" rx="14" fill="none" stroke="#1C1C1C"/>
"""
    css = """
  .rise{animation:rise 1s var(--ease) both}
  .r1{animation-delay:.15s}.r2{animation-delay:.3s}.r3{animation-delay:.5s}
  .r4{animation-delay:.68s}.r5{animation-delay:.8s}
  @keyframes rise{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}
  .photo{animation:slide 1.3s var(--ease) .2s both}
  @keyframes slide{from{opacity:0;transform:translateX(28px)}to{opacity:1;transform:none}}
  .mark,.lang{animation:fade .8s ease .05s both}
  @keyframes fade{from{opacity:0}to{opacity:1}}
  .float{transform-box:fill-box;transform-origin:center;animation:drift 7s ease-in-out infinite alternate}
  .f2{animation-duration:5.5s;animation-delay:-2s}.f3{animation-duration:6.5s;animation-delay:-1s}
  .f4{animation-duration:8s;animation-delay:-3s}
  @keyframes drift{0%{transform:translate(0,0) rotate(0)}50%{transform:translate(6px,-9px) rotate(45deg)}100%{transform:translate(-5px,6px) rotate(90deg)}}
  .cta{animation:glow 3.2s ease-in-out 1.8s infinite}
  @keyframes glow{0%,100%{opacity:1}50%{opacity:.82}}
"""
    svg("hero.svg", W, H, body, css, [500, 700, 800, 900],
        "Hello, I'm Ahmed Mechrir. Software engineer at the intersection of code and creativity.")


# ---------------------------------------------------------------- pillars
def pillars():
    W, H = 900, 190
    cards = [
        ("<CODER />", ["I write code that's clean,", "efficient and built to last."]),
        ("DESIGNER :)", ["I design interfaces that feel", "natural and look intentional."]),
        ("COLLABORATOR", ["I believe the best ideas grow when", "people share what they know."]),
    ]
    body = [f'<rect class="ground" width="{W}" height="{H}" rx="14"/>',
            f'<rect width="{W-1}" height="{H-1}" x=".5" y=".5" rx="14" fill="none" stroke="#1C1C1C"/>']
    for i, (head, lines) in enumerate(cards):
        x = 40 + i * 284
        body.append(f'''
<g class="card c{i}">
  <rect x="{x}" y="40" width="252" height="2" fill="#1C1C1C"/>
  <rect class="bar signal" x="{x}" y="40" width="252" height="2"/>
  <text class="t head" x="{x}" y="82" font-size="17" font-weight="800">{escape(head)}</text>
  <text class="t body" font-size="14" font-weight="500">
    <tspan x="{x}" y="114">{escape(lines[0])}</tspan>
    <tspan x="{x}" y="136">{escape(lines[1])}</tspan>
  </text>
  <rect class="cover ground" x="{x - 2}" y="98" width="262" height="46"/>
  <text class="t signal cursor" x="{x}" y="164" font-size="16" font-weight="800">_</text>
</g>''')
    css = """
  .head{fill:var(--ink)} .body{fill:var(--muted)}
  .card .head{animation:headOn 9s linear infinite}
  .card .body{animation:bodyOn 9s linear infinite}
  .card .bar{transform-box:fill-box;transform-origin:left;animation:bar 9s linear infinite}
  .card .cover{transform-box:fill-box;animation:type 9s steps(28,end) infinite}
  .card .cursor{animation:blink 9s linear infinite}
  .cover{transform:translateX(266px)}
  @keyframes headOn{0%{fill:#3A3A3A}3%,31%{fill:#FFFFFF}36%,100%{fill:#3A3A3A}}
  @keyframes bodyOn{0%{fill:#3A3A3A}3%,31%{fill:#D6D6D6}36%,100%{fill:#3A3A3A}}
  @keyframes bar{0%{transform:scaleX(0)}33%{transform:scaleX(1)}34%,100%{transform:scaleX(0)}}
  @keyframes type{0%{transform:translateX(0)}18%,98%{transform:translateX(266px)}99%,100%{transform:translateX(0)}}
  @keyframes blink{0%,4%,8%,12%,16%,20%,24%,28%,32%{opacity:1}2%,6%,10%,14%,18%,22%,26%,30%{opacity:0}34%,100%{opacity:0}}
"""
    # Negative delays start the later cards mid-cycle (dim, typed), so each
    # card takes its 3-second turn in order with nothing hidden while it waits.
    css += (".c1 .head,.c1 .body,.c1 .bar,.c1 .cover,.c1 .cursor{animation-delay:-6s}"
            ".c2 .head,.c2 .body,.c2 .bar,.c2 .cover,.c2 .cursor{animation-delay:-3s}")
    svg("pillars.svg", W, H, "\n".join(body), css, [500, 800],
        "Coder: I write code that's clean, efficient and built to last. "
        "Designer: I design interfaces that feel natural and look intentional. "
        "Collaborator: I believe the best ideas grow when people share what they know.")


# ---------------------------------------------------------------- stack
# Taken from the repositories on github.com/Ahmed-Mechrir (WasteLoop's README,
# repo languages). Edit freely: the card resizes to the longest column.
STACK = [
    ("FRONT-END", ["Next.js", "React", "TypeScript", "JavaScript", "Tailwind CSS", "HTML & CSS"]),
    ("BACK-END", ["Laravel", "PHP", "REST APIs", "C# / .NET", "Python", "C++"]),
    ("MOBILE", ["Flutter", "Dart", "Riverpod"]),
    ("QUALITY", ["SonarQube", "PHPUnit", "Git"]),
]


def stack():
    top, step, cw, gap = 196, 44, 190, 16
    rows = max(len(items) for _, items in STACK)
    W, H = 900, top + rows * step + 24
    body = [f'<rect class="ground" width="{W}" height="{H}" rx="14"/>',
            f'<rect width="{W-1}" height="{H-1}" x=".5" y=".5" rx="14" fill="none" stroke="#1C1C1C"/>',
            '<text class="t ink rise" x="40" y="86" font-size="44" font-weight="900">Skills <tspan class="signal">&amp;</tspan> stack.</text>',
            '<text class="t muted rise d1" x="40" y="122" font-size="14" font-weight="500">What I reach for to take an idea from a sketch to production.</text>']
    k = 0
    total = sum(len(i) for _, i in STACK)
    cycle = total * 0.45
    for c, (group, items) in enumerate(STACK):
        x = 40 + c * (cw + gap + 4)
        body.append(f'<g class="pop" style="animation-delay:{.35 + c * .08:.2f}s">'
                    f'<text class="t signal" x="{x}" y="{top - 20}" font-size="11" font-weight="700" letter-spacing="1.4">{group}</text>'
                    f'<rect x="{x}" y="{top - 10}" width="{cw}" height="1" fill="#282828"/></g>')
        for r, name in enumerate(items):
            y = top + r * step
            body.append(f'''
<g class="pop" style="animation-delay:{.45 + c * .08 + r * .06:.2f}s">
  <rect class="chip" style="animation-delay:{1.6 + k * .45:.2f}s" x="{x + .5}" y="{y + .5}" width="{cw - 1}" height="33" rx="5"/>
  <rect class="signal sq" style="animation-delay:{1.6 + k * .45:.2f}s" x="{x + 14}" y="{y + 13}" width="8" height="8"/>
  <text class="t ink" x="{x + 32}" y="{y + 22}" font-size="13" font-weight="700">{escape(name)}</text>
</g>''')
            k += 1
    css = f"""
  .rise{{animation:rise .9s var(--ease) .1s both}} .d1{{animation-delay:.22s}}
  @keyframes rise{{from{{opacity:0;transform:translateY(22px)}}to{{opacity:1;transform:none}}}}
  .pop{{animation:pop .7s var(--ease) both}}
  @keyframes pop{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
  .chip{{fill:#111111;stroke:#2A2A2A;animation:lit {cycle:.2f}s ease-in-out infinite}}
  @keyframes lit{{0%,12%{{stroke:#0F33FF;fill:#0F1433}}22%,100%{{stroke:#2A2A2A;fill:#111111}}}}
  .sq{{transform-box:fill-box;transform-origin:center;animation:turn {cycle:.2f}s var(--ease) infinite}}
  @keyframes turn{{0%{{transform:rotate(0)}}12%,100%{{transform:rotate(90deg)}}}}
"""
    svg("stack.svg", W, H, "\n".join(body), css, [500, 700, 900],
        "Skills and stack. " + "; ".join(f"{g.title()}: {', '.join(i)}" for g, i in STACK))


# ---------------------------------------------------------------- talk
def talk():
    W, H = 900, 210
    body = f"""
<rect class="ground" width="{W}" height="{H}" rx="14"/>
<rect width="{W-1}" height="{H-1}" x=".5" y=".5" rx="14" fill="none" stroke="#1C1C1C"/>
<circle class="float" cx="820" cy="58" r="9" fill="none" stroke="#0F33FF" stroke-width="2"/>
<rect class="float f2 signal" x="760" y="150" width="8" height="8"/>
<text class="t ink rise" x="40" y="96" font-size="58" font-weight="900">Let's talk<tspan class="signal">.</tspan></text>
<circle class="pulse" cx="337" cy="89" r="7" fill="none" stroke="#0F33FF" stroke-width="2"/>
<text class="t muted rise d1" x="40" y="132" font-size="14" font-weight="500">Pick a reason and tell me a bit. I'll get back within 24h.</text>
<text class="t ink rise d2" x="40" y="172" font-size="16" font-weight="700">contact@ahmedmechrir.me</text>
<text class="t ink rise d2" x="290" y="172" font-size="16" font-weight="700">+212 694 121 593</text>
"""
    css = """
  .rise{animation:rise .9s var(--ease) .1s both}.d1{animation-delay:.25s}.d2{animation-delay:.4s}
  @keyframes rise{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
  .pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.4s ease-in-out 1s infinite}
  @keyframes pulse{0%{transform:scale(.6);opacity:0}15%{opacity:1}70%,100%{transform:scale(2.6);opacity:0}}
  .float{transform-box:fill-box;transform-origin:center;animation:drift 7s ease-in-out infinite alternate}
  .f2{animation-duration:5.5s;animation-delay:-2s}
  @keyframes drift{0%{transform:translate(0,0) rotate(0)}100%{transform:translate(-6px,8px) rotate(90deg)}}
"""
    svg("talk.svg", W, H, body, css, [500, 700, 900],
        "Let's talk. contact@ahmedmechrir.me, +212 694 121 593")


# ---------------------------------------------------------------- link buttons
BUTTONS = ["LinkedIn", "Dribbble", "Stack Overflow", "X", "Instagram", "Facebook",
           "Reddit", "WhatsApp", "Telegram", "Email", "Website"]


def button(label):
    text = label.upper()
    w = int(len(text) * 9.6 + 52)
    h = 38
    body = f"""
<rect class="ground" x=".5" y=".5" width="{w-1}" height="{h-1}" rx="5" stroke="#2E2E2E"/>
<rect class="signal dot" x="16" y="15" width="8" height="8"/>
<text class="t ink" x="34" y="23.5" font-size="11" font-weight="700" letter-spacing="1.4">{escape(text)}</text>
"""
    css = """
  .dot{transform-box:fill-box;transform-origin:center;animation:spin 6s var(--ease) infinite}
  @keyframes spin{0%,70%{transform:rotate(0)}85%,100%{transform:rotate(90deg)}}
"""
    slug = label.lower().replace(" ", "-")
    svg(f"btn-{slug}.svg", w, h, body, css, [700], label)


if __name__ == "__main__":
    photo = sys.argv[1] if len(sys.argv) > 1 else None
    hero(photo)
    pillars()
    stack()
    talk()
    for b in BUTTONS:
        button(b)
