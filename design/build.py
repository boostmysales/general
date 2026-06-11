#!/usr/bin/env python3
"""Boost My Sales – Closer-Recruiting Creative generator.

Renders the ad creative in all Meta formats (Feed 1:1, Portrait 4:5, Story 9:16)
by compositing the brand text/layout over a background photo.

Background source priority per format:
  assets/chair.jpg            (single master photo, auto-cropped per format)  OR
  assets/chair_<format>.jpg   (hand-cropped per format, overrides master)     OR
  assets/placeholder_<format>.jpg  (fallback preview)

Usage:
  python build.py            # render all formats
  python build.py square     # render one format
"""
import base64, mimetypes, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CHROME = "/opt/pw-browsers/chromium-1194/chrome-linux/chrome"

FORMATS = {
    "square":   dict(w=1080, h=1080, label="Feed 1:1",     pad=86,  hl=68, sub=29, gap=24, cta=33, badge=22, focus="50% 42%"),
    "portrait": dict(w=1080, h=1350, label="Portrait 4:5", pad=92,  hl=74, sub=30, gap=28, cta=34, badge=23, focus="50% 44%"),
    "story":    dict(w=1080, h=1920, label="Story 9:16",   pad=104, hl=84, sub=33, gap=40, cta=37, badge=24, focus="50% 46%"),
}

INTER_CSS = open(os.path.join(ROOT, "assets", "inter.css")).read()

def data_uri(path):
    mt = mimetypes.guess_type(path)[0] or "image/jpeg"
    return f"data:{mt};base64," + base64.b64encode(open(path, "rb").read()).decode()

def bg_for(fmt):
    a = os.path.join(ROOT, "assets")
    for cand in (f"chair_{fmt}.jpg", f"chair_{fmt}.png", "chair.jpg", "chair.png", "chair.jpeg"):
        p = os.path.join(a, cand)
        if os.path.exists(p):
            return data_uri(p), False
    return data_uri(os.path.join(a, f"placeholder_{fmt}.jpg")), True

def logo_html():
    for cand in ("logo.png", "logo.jpg", "logo.webp"):
        p = os.path.join(ROOT, "assets", cand)
        if os.path.exists(p):
            return f'<img class="logo-img" src="{data_uri(p)}" alt="Boost My Sales">'
    return '<div class="wordmark">BOOST&nbsp;MY&nbsp;SALES</div>'

def html(fmt, cfg):
    bg, placeholder = bg_for(fmt)
    ph_note = '<div class="phnote">Platzhalter – dein Foto kommt hierhin</div>' if placeholder else ''
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{INTER_CSS}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{cfg['w']}px;height:{cfg['h']}px;overflow:hidden}}
body{{font-family:'Inter',sans-serif;-webkit-font-smoothing:antialiased;position:relative;background:#070809}}
.bg{{position:absolute;inset:0;background:url('{bg}') center/cover no-repeat;background-position:{cfg['focus']}}}
/* brand scrim: black + faint gold glow for legibility */
.scrim{{position:absolute;inset:0;background:
   radial-gradient(120% 70% at 50% 30%, rgba(201,160,70,.16), rgba(201,160,70,0) 60%),
   linear-gradient(180deg, rgba(7,8,9,.94) 0%, rgba(8,9,11,.80) 32%, rgba(8,9,11,.84) 60%, rgba(6,7,8,.97) 100%);}}
.grain{{position:absolute;inset:0;opacity:.05;mix-blend-mode:overlay;
   background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");}}
.frame{{position:absolute;inset:26px;border:1px solid rgba(212,178,96,.28);border-radius:22px;pointer-events:none}}
.wrap{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;
   gap:{cfg['gap']}px;padding:{cfg['pad']}px {cfg['pad']-10}px;text-align:center}}
.wordmark{{font-weight:800;letter-spacing:.22em;font-size:24px;
   background:linear-gradient(180deg,#F4DC9A,#C99B3F);-webkit-background-clip:text;background-clip:text;color:transparent;margin-bottom:4px}}
.logo-img{{height:54px;width:auto;object-fit:contain;margin-bottom:4px;
   filter:drop-shadow(0 2px 14px rgba(0,0,0,.5))}}
.badge{{display:inline-flex;align-items:center;gap:9px;font-size:{cfg['badge']}px;font-weight:500;color:#EFE7D5;
   padding:11px 22px;border:1px solid rgba(212,178,96,.45);border-radius:999px;
   background:rgba(20,17,11,.55);backdrop-filter:blur(4px);letter-spacing:.005em}}
.badge .dot{{width:7px;height:7px;border-radius:50%;background:linear-gradient(180deg,#F4DC9A,#C99B3F);box-shadow:0 0 10px rgba(212,178,96,.9)}}
h1{{font-weight:800;font-size:{cfg['hl']}px;line-height:1.06;letter-spacing:-.015em;color:#FFFFFF;
   text-shadow:0 2px 30px rgba(0,0,0,.5)}}
h1 .gold{{background:linear-gradient(135deg,#F6E0A0 0%,#D9B45A 42%,#B5832F 100%);
   -webkit-background-clip:text;background-clip:text;color:transparent}}
.sub{{font-size:{cfg['sub']}px;font-weight:400;line-height:1.5;color:rgba(244,241,234,.80);max-width:760px}}
.checks{{display:flex;flex-direction:column;gap:14px;width:100%;max-width:720px}}
.chk{{display:flex;align-items:center;gap:16px;text-align:left;
   padding:17px 22px;border-radius:16px;border:1px solid rgba(212,178,96,.22);
   background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.03));
   box-shadow:inset 0 1px 0 rgba(255,255,255,.06)}}
.chk .ic{{flex:0 0 auto;width:34px;height:34px;border-radius:50%;
   background:linear-gradient(180deg,#F4DC9A,#C99B3F);display:flex;align-items:center;justify-content:center;
   box-shadow:0 4px 14px rgba(201,160,70,.45)}}
.chk .ic svg{{width:18px;height:18px}}
.chk span{{font-size:26px;font-weight:600;color:#F6F3EC;letter-spacing:-.005em}}
.cta{{display:inline-flex;align-items:center;gap:14px;margin-top:6px;
   padding:24px 46px;border-radius:18px;font-weight:800;font-size:{cfg['cta']}px;letter-spacing:.005em;color:#1A1206;
   background:linear-gradient(135deg,#F6E0A0 0%,#D9B45A 45%,#C49A45 100%);
   box-shadow:0 14px 40px rgba(201,160,70,.42),inset 0 1px 0 rgba(255,255,255,.55);}}
.cta .arr{{font-size:{cfg['cta']+2}px;line-height:1}}
.phnote{{position:absolute;left:50%;top:14px;transform:translateX(-50%);z-index:9;
   font-size:14px;letter-spacing:.18em;text-transform:uppercase;color:rgba(244,221,154,.85);
   border:1px solid rgba(244,221,154,.4);border-radius:999px;padding:6px 14px;background:rgba(0,0,0,.45)}}
</style></head><body>
<div class="bg"></div><div class="scrim"></div><div class="grain"></div><div class="frame"></div>
{ph_note}
<div class="wrap">
  {logo_html()}
  <div class="badge"><span class="dot"></span>Für Agenturen, die aktiv nach Vertrieblern suchen</div>
  <h1>Du weißt, dass du einen<br><span class="gold">Closer</span> brauchst.<br>Du weißt nur nicht, <span class="gold">WEN.</span></h1>
  <div class="sub">Der Markt ist voll von mittelmäßigen Bewerbern.<br>Wir haben die <b>Top&nbsp;3&nbsp;%</b> bereits für dich herausgefiltert.</div>
  <div class="checks">
    {''.join(f'<div class="chk"><span class="ic"><svg viewBox="0 0 24 24" fill="none"><path d="M5 13l4 4L19 7" stroke="#1A1206" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg></span><span>{t}</span></div>' for t in ["Mehrfach geprüfte Setter &amp; Closer","Fit zu deinem Angebot &amp; deiner Kultur","30-Tage-Garantie — kein Risiko für dich"])}
  </div>
  <div class="cta">Jetzt deinen Closer finden <span class="arr">→</span></div>
</div>
</body></html>"""

def render(fmt):
    cfg = FORMATS[fmt]
    htmlp = os.path.join(ROOT, f"_{fmt}.html")
    outp = os.path.join(ROOT, "out", f"closer_{fmt}_{cfg['w']}x{cfg['h']}.png")
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    open(htmlp, "w").write(html(fmt, cfg))
    subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu",
        "--hide-scrollbars", "--force-device-scale-factor=1",
        f"--window-size={cfg['w']},{cfg['h']}", "--default-background-color=00000000",
        "--virtual-time-budget=6000", f"--screenshot={outp}", f"file://{htmlp}"],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(htmlp)
    print("rendered", outp)

if __name__ == "__main__":
    targets = sys.argv[1:] or list(FORMATS)
    for t in targets:
        render(t)
