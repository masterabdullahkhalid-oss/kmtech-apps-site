#!/usr/bin/env python3
"""Last step after the other builders. Safe to run again and again.

    python scripts/refresh.py

- apps that went live or left Google Play (LIVE_NEW, GONE)
- search titles and descriptions of the app pages, from _content.json
- "More from" cards: only apps that are live on Google Play, the same kind first
- a source tag on every install button, so Play Console counts installs from this site
- sitemap.xml with every page that search engines may show
"""
import datetime, glob, html, json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
BASE = "https://masterabdullahkhalid-oss.github.io/kmtech-apps-site/"
PLAY = "https://play.google.com/store/apps/details?id="
esc = lambda s: html.escape(s or "", quote=True)
read = lambda p: open(p, encoding="utf-8").read()
def write(p, s): open(p, "w", encoding="utf-8", newline="\n").write(s)

# slug: (package, kind). Checked on Google Play on 31 Dec 2026.
LIVE = {
    "image-to-pdf": ("km.tech.alldocs", "work"), "barcode-scanner": ("com.barcodescanner.qrcodereaders", "work"),
    "ledger-x-360": ("com.ledgerx360", "work"), "noteora-notes": ("com.km.noteora", "work"),
    "keyloom-keyboard": ("com.kmtech.keyloomkeyboard", "tools"), "keeplock": ("com.kmtech.keeplock", "tools"),
    "flashlight-alert": ("com.km.clicktoglowblink", "tools"), "talkkeep-call-recorder": ("com.khalidmustafatech.talkkeep", "tools"),
    "eyecon-360": ("com.km.eyecon360", "chat"), "km-status-saver": ("km.status.saver", "chat"), "status-saver": ("com.kmtech.statussaver", "chat"),
    "video-to-mp3": ("com.km.audioextractor360", "video"), "video-splitter-360": ("com.km.videosplitter360", "video"),
    "all-video-downloader": ("com.kmtech.allvideodownloader", "video"), "vidgrab": ("com.kmtech.vidgrab", "video"), "feedgrab": ("com.kmtech.feedgrab", "video"),
    "reelgrab": ("com.kmtech.reelgrab", "video"), "liksaver": ("com.kmtech.liksaver", "video"),
    "arrow-game": ("com.kmtech.arrows", "games"), "arrow-maze-zig-arrow": ("com.kmtech.arrowmaze", "games"), "gem-blast-match-3": ("com.kmtech.gemblast", "games"),
    "water-sort": ("com.kmtech.watersort", "games"), "sink-hole-teeter": ("com.sinkhole.teeter", "games"),
}
NEAR = {"chat": ["video", "tools"], "video": ["chat", "work"], "work": ["tools", "chat"], "tools": ["work", "chat"], "games": ["tools", "work"]}
KM = "km-status-saver"
GONE = "eyecon-status-saver-360"  # not on Google Play any more: its page stays and points to KM Status Saver
content = json.loads(read("_content.json"))
content[KM] = {
    "tagline": "Statuses, video clips, audio and direct chat in one app",
    "short": "Save statuses, split videos and open direct chats without saving contacts.",
    "pitch": "KM Status Saver keeps the photo and video statuses you have already viewed, splits long videos into clips, takes the audio out of a video and opens a chat without saving the number.",
    "features": ["Save viewed photo and video statuses", "Split long videos into clips", "Extract audio from your videos", "Open a chat without adding a contact"]}
content["keyloom-keyboard"] = {
    "tagline": "One keyboard for English, Urdu, Arabic, Hindi and more",
    "short": "Android keyboard with Urdu and Arabic, themes, gesture typing and suggestions.",
    "pitch": "Keyloom is an Android keyboard for people who write in more than one language. It has English, Urdu, Arabic, Hindi and other languages, right-to-left typing, themes, gesture typing, emoji and suggestions.",
    "features": ["English, Urdu, Arabic, Hindi and more", "Right-to-left typing for Urdu and Arabic", "Themes, gesture typing and emoji"]}
write("_content.json", json.dumps(content, ensure_ascii=False, indent=1) + "\n")

# The page, privacy policy and name of the two apps made from the Status Saver page.
MADE = {KM: ("KM Status Saver & Video Tools", "kmstatussaver"), "keyloom-keyboard": ("Keyloom Keyboard", "keyloom")}
def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + "</script>"

def make(slug):
    name, policy = MADE[slug]; c = content[slug]; s = read("detail/status-saver.html"); old = content["status-saver"]
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>\n', "", s)
    s = re.sub(r'<section class="faq">.*?</section>', "<!--faq-->", s, flags=re.S)
    qa = [(f"What is {name}?", c["pitch"]), (f"What can {name} do?", "; ".join(c["features"]) + "."),
          (f"Is {name} free to download?", f"Yes. {name} is free to download on Google Play."),
          (f"Who develops {name}?", f"{name} is developed by Khalid Mustafa Tech, an independent Android app developer.")]
    s = s.replace("<!--faq-->", f'<section class="faq"><h2>{esc(name)}: questions and answers</h2>' + "".join(f'<details><summary>{esc(q)}</summary><div class="a">{esc(a)}</div></details>' for q, a in qa) + "</section>")
    s = s.replace("</head>", ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}) + "\n</head>", 1)
    s = re.sub(r'(<p class="tagline">).*?(</p>)', lambda m: m[1] + esc(c["tagline"]) + m[2], s, count=1)
    s = re.sub(r'(<p class="pitch">).*?(</p>)', lambda m: m[1] + esc(c["pitch"]) + m[2], s, flags=re.S)
    s = re.sub(r'(<ul class="feat">).*?(</ul>)', lambda m: m[1] + "".join(f"<li>{esc(f)}</li>" for f in c["features"]) + m[2], s, flags=re.S)
    s = s.replace("Status Saver - Download Share", "\0").replace("detail/status-saver.html", f"detail/{slug}.html").replace("icons/status-saver.png", f"icons/{slug}.png")
    s = s.replace("privacy/statussaver.html", f"privacy/{policy}.html").replace("com.kmtech.statussaver", LIVE[slug][0])
    head, body = s.split("</head>", 1)
    write(f"detail/{slug}.html", re.sub("\0", lambda m: name, head) + "</head>" + body.replace("\0", esc(name)))

SVG = re.search(r'<a class="btn install"[^>]*>(<svg.*?</svg>)', read("detail/status-saver.html"), re.S)[1]
def card(slug, name, up, cat):
    c = content[slug]
    return (f'<div class="card reveal"{cat}>\n      <img class="icon" src="{up}assets/icons/{slug}.png" alt="{esc(name)}" loading="lazy" width="60" height="60">\n      <div class="card-body">\n'
            f'        <h3>{esc(name)}</h3>\n        <p class="tagline">{esc(c["tagline"])}</p>\n        <p class="desc">{esc(c["short"])}</p>\n'
            f'        <div class="card-actions"><a class="btn install" href="{PLAY}{LIVE[slug][0]}">{SVG}<span>Install Now</span></a><a class="btn ghost" href="{up}detail/{slug}.html">Details</a></div>\n      </div></div>')
CARD = r'<div class="card reveal"[^>]*>\s*<img class="icon" src="[^"]*/%s\.png".*?</div>\s*</div>\s*</div>'

for slug in MADE: make(slug)
s = read("index.html")
s, n = re.subn(CARD % GONE, lambda m: card(KM, MADE[KM][0], "", ' data-cat="video"') + card("keyloom-keyboard", "Keyloom Keyboard", "", ' data-cat="tools"'), s, flags=re.S)
if n:
    s = s.replace("Eyecon Status Saver 360", MADE[KM][0]).replace(f"detail/{GONE}.html", f"detail/{KM}.html")
s = re.sub(r'(<h2>Available on Google Play</h2><span class="count">)\d+', lambda m: m[1] + str(len(re.findall('class="card reveal"', s[s.index('id="live"'):s.index("<h2>Coming soon</h2>")]))), s)
s = s.replace('content="Download useful, privacy-respecting Android apps by Khalid Mustafa Tech — call recorder, video downloader, status saver, app lock, notes, utilities and games on Google Play."',
              'content="Free Android apps by Khalid Mustafa Tech: PDF tools, call recorder, MP3 converter, status saver, app lock, keyboard, notes, ledger and games."')
write("index.html", s)
p = "best/whatsapp-status-saver-apps.html"; s = read(p)
s = re.sub(CARD % GONE, lambda m: card(KM, MADE[KM][0], "../", ""), s, flags=re.S)
write(p, s.replace("Eyecon Status Saver 360", esc(MADE[KM][0]).replace("&amp;", "and")).replace(f"detail/{GONE}.html", f"detail/{KM}.html"))

# The app that left Google Play: say so, no install button, and show where to go.
p = f"detail/{GONE}.html"; s = read(p)
if "<!--gone-->" not in s:
    s = re.sub(r'<div class="card-actions">.*?</div>', f'<!--gone--><div class="card-actions"><a class="btn" href="{KM}.html">See KM Status Saver</a><a class="btn ghost" href="../privacy/{GONE}.html">Privacy Policy</a></div>', s, count=1, flags=re.S)
    s = re.sub(r'<div class="get-cta".*?</article>', '<p class="pitch">Eyecon Status Saver 360 is not on Google Play at the moment. KM Status Saver does the same job and is available.</p>\n</article>', s, flags=re.S)
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "(?:FAQPage|SoftwareApplication)".*?</script>\n', "", s)
    s = re.sub(r'<style>\.faq.*?</section>', "", s, flags=re.S)
    s = s.replace("</head>", '<meta name="robots" content="noindex, follow">\n</head>', 1)
    write(p, s)

names = {x: html.unescape(re.search(r"<h1>(.*?)</h1>", read(f"detail/{x}.html"))[1]) for x in LIVE}
def sentences(t, n):
    out = ""
    for x in re.split(r"(?<=[.!?])\s+", t):
        if len(out) + len(x) + 1 > n: break
        out = (out + " " + x).strip()
    return out
for path in sorted(glob.glob("detail/*.html")):
    slug = os.path.basename(path)[:-5]; s = read(path); c = content.get(slug)
    if c and slug not in (GONE, "vidgrab"):
        name = html.unescape(re.search(r"<h1>(.*?)</h1>", s)[1])
        title = next((t for t in (f'{name}: {c["tagline"]} | KM Tech', f'{name}: {c["tagline"]}', f"{name} for Android | Khalid Mustafa Tech", f"{name} | Khalid Mustafa Tech") if len(t) <= 65), name)
        desc = sentences(c["pitch"], 160)
        if len(desc) < 70: desc = sentences(f'{c["short"]} {". ".join(c["features"])}. Android app by Khalid Mustafa Tech.', 160)
        t, d = esc(title), esc(desc)
        s = re.sub(r"<title>.*?</title>", lambda m: f"<title>{t}</title>", s, count=1)
        s = re.sub(r'(<meta (?:name|property)="(?:og:title|twitter:title)" content=")[^"]*', lambda m: m[1] + t, s)
        s = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m[1] + d, s)
        def app(m):
            o = json.loads(m[1]); o["description"] = desc
            if slug in LIVE:
                o["downloadUrl"] = o["installUrl"] = PLAY + LIVE[slug][0]; o["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "USD"}
            return ld(o)
        s = re.sub(r'<script type="application/ld\+json">(\{"@context": "https://schema.org", "@type": "SoftwareApplication".*?\})</script>', app, s)
    kind = LIVE.get(slug, ("", "games" if slug == "fruit-match-puzzle" else "video" if slug not in ("voice-reader-ai", "spacetidy", "screen-recorder-pro-x") else "tools"))[1]
    pool = [x for k in [kind] + NEAR[kind] for x in LIVE if LIVE[x][1] == k and x != slug]
    i = sum(map(ord, slug)) % max(1, sum(LIVE[x][1] == kind for x in pool)); same = [x for x in pool if LIVE[x][1] == kind]
    near = [x for x in pool if LIVE[x][1] != kind]; pick = ((same[i:] + same[:i])[:4] + near)[:6]
    cards = "".join(f'<a class="card reveal" href="../detail/{x}.html" style="text-decoration:none;color:inherit"><img class="icon" src="../assets/icons/{x}.png" alt="" loading="lazy" width="60" height="60"><div class="card-body"><h3>{esc(names[x])}</h3><p class="tagline">{esc(content[x]["tagline"] if x in content else "")}</p></div></a>' for x in pick)
    s, n = re.subn(r'(<h2>More from Khalid Mustafa Tech</h2></div><div class="grid">).*?(</div></section>)(?=\s*(?:<style>|<section|</main>))', lambda m: m[1] + cards + m[2], s, count=1, flags=re.S)
    if n != 1:
        s = s.replace("</article>", f'</article>\n<section class="sec"><div class="sec-head"><span class="dot"></span><h2>More from Khalid Mustafa Tech</h2></div><div class="grid">{cards}</div></section>', 1)
    write(path, s)

# Source tag on install buttons. Privacy pages and structured data keep the plain address.
tagged = 0
for path in glob.glob("**/*.html", recursive=True):
    path = path.replace("\\", "/")
    if path.startswith("privacy/"): continue
    place = "home" if path == "index.html" else path.split("/")[0].replace(".html", "")
    s = read(path)
    s, n = re.subn(r'href="(https://play\.google\.com/store/apps/details\?id=[\w.]+)"', lambda m: f'href="{m[1]}&amp;referrer=utm_source%3Dkmtech_site%26utm_medium%3D{place}"', s)
    if n: write(path, s); tagged += n

today = datetime.date.today().isoformat(); old = dict(re.findall(r"<loc>(.*?)</loc><lastmod>(.*?)</lastmod>", read("sitemap.xml")))
changed = set(subprocess.run(["git", "status", "--porcelain", "-uall"], capture_output=True, text=True).stdout.replace("\\", "/").split())
rows = []
for path in sorted(glob.glob("**/*.html", recursive=True)):
    path = path.replace("\\", "/")
    s = read(path)
    if path == "404.html" or path.startswith("google") or re.search(r'name="robots" content="noindex', s): continue
    loc = BASE + re.sub(r"(^|/)index\.html$", r"\1", path); can = re.search(r'rel="canonical" href="(.*?)"', s)
    loc = can[1] if can else loc
    pr = "1.0" if path == "index.html" else {"best": "0.9", "apps": "0.9", "guides": "0.8", "detail": "0.8", "vidgrab": "0.8", "privacy": "0.3"}.get(path.split("/")[0], "0.5")
    rows.append(f'  <url><loc>{loc}</loc><lastmod>{today if path in changed or loc not in old else old[loc]}</lastmod><priority>{pr}</priority></url>')
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n")
print("install links tagged:", tagged, "| sitemap:", len(rows))
