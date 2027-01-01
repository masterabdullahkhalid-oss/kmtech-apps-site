"""Put the "Follow us" row in every page footer and in the page generators.

Safe to run again: it replaces its own row. Change an address in LINKS and rerun.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINKS = [
    ("yt", "YouTube", "https://www.youtube.com/@KhalidMustafaTech"),
    ("tt", "TikTok", "https://www.tiktok.com/@khalidmustafatech"),
    ("ig", "Instagram", "https://www.instagram.com/khalidmustafatech/"),
    ("fb", "Facebook", "https://www.facebook.com/profile.php?id=61598402515198"),
    ("pin", "Pinterest", "https://www.pinterest.com/masterabdullahkhalid/"),
    ("th", "Threads", "https://www.threads.com/@khalidmustafatech"),
    ("gh", "GitHub", "https://github.com/masterabdullahkhalid-oss"),
]
PLAY = "https://play.google.com/store/apps/developer?id=Khalid+Mustafa+Tech"
COPY = "  <p>&copy; 2026 Khalid Mustafa Tech."
ROW = '  <p class="social">' + "".join(
    f'<a class="so-{k}" href="{u}" target="_blank" rel="me noopener">{n}</a>' for k, n, u in LINKS
) + "</p>\n"
OLD_ROW = re.compile(r'  <p class="social">.*?</p>\n')
SAME_AS = re.compile(r'"sameAs": \["' + re.escape(PLAY) + r'"[^\]]*\]')
NEW_SAME_AS = '"sameAs": [' + ", ".join(f'"{u}"' for u in [PLAY] + [l[2] for l in LINKS]) + "]"


# "Apps" in the menu leads to the page with all apps; the logo still leads to this site's own start page.
ALL_APPS = "https://vidgrabweb.com/apps/"
MENU = re.compile(r'(<nav(?: lang="en")?>\s*<a )href="(?:\.\./)*index\.html"')


def update(path):
    raw = path.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    text = OLD_ROW.sub("", raw.replace("\r\n", "\n"))
    text = text.replace(COPY, ROW + COPY)
    text = SAME_AS.sub(lambda m: NEW_SAME_AS, text)
    lang = path.stem if path.parent.name == "vidgrab" and path.stem in ("ar", "es", "hi", "id", "pt") else ""
    text = MENU.sub(lambda m: f'{m[1]}href="{ALL_APPS.replace("apps/", lang + "/apps/") if lang else ALL_APPS}"', text)
    text = re.sub(r"style\.css\?v=9\b", "style.css?v=10", text)
    out = text.replace("\n", "\r\n") if crlf else text
    if out != raw:
        path.write_bytes(out.encode("utf-8"))
    return ROW in text


if __name__ == "__main__":
    pages = [p for p in ROOT.rglob("*.html") if ".git" not in p.parts]
    done = sum(update(p) for p in pages)
    gens = [n for n in ("build_apps.py", "build_categories.py", "build_vidgrab.py") if update(ROOT / "scripts" / n)]
    print(f"{done} of {len(pages)} pages, generators: {', '.join(gens)}")
