"""Builds the browser apps, terms, privacy hub and related homepage parts.

Safe to run again: every change is either a full page this script owns or an
idempotent edit. Run from anywhere:  python scripts/build_apps.py
"""
import glob, html, json, os, re

from tool_content import CONTENT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
BASE = 'https://masterabdullahkhalid-oss.github.io/kmtech-apps-site/'
PLAY = 'https://play.google.com/store/apps/developer?id=Khalid+Mustafa+Tech'
MAIL = 'masterabdullahkhalid@gmail.com'
TODAY, TODAY_TEXT = '2026-12-24', '24 December 2026'
UPDATED, UPDATED_TEXT = '2026-12-28', '28 December 2026'   # web apps and their privacy policy
E = html.escape


def read(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


def write(p, s):
    if os.path.exists(p) and read(p) == s:
        return
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)
    print('wrote', p)


def page(path, title, desc, body, up='../', extra='', schema=None, lang='en'):
    url = BASE + path.replace('index.html', '')
    ld = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>\n' if schema else ''
    write(path, f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta name="theme-color" content="#060910">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml"><link rel="manifest" href="{up}manifest.webmanifest">
<meta property="og:type" content="website"><meta property="og:site_name" content="Khalid Mustafa Tech">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet"><link rel="stylesheet" href="{up}style.css?v=10">{extra}
{ld}</head><body>
<header class="site-head"><div class="wrap">
  <a class="brand" href="{up}index.html"><span class="logo-mark">KM</span><span><b>Khalid Mustafa Tech</b></span></a>
  <nav><a href="{up}index.html">Android apps</a><a href="{up}apps/index.html">Web apps</a><a href="{up}guides/index.html">Guides</a><a href="{up}about.html">About</a></nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer class="site-foot"><div class="wrap">
  <p><a href="{up}apps/index.html">Web apps</a> &middot; <a href="{up}guides/index.html">How-to guides</a> &middot; <a href="{up}privacy/index.html">Privacy</a> &middot; <a href="{up}terms.html">Terms</a> &middot; <a href="{up}contact.html">Contact</a> &middot; <a href="{up}credits.html">Open-source credits</a> &middot; <a href="{PLAY}">Google Play</a> &middot; <a href="mailto:{MAIL}">{MAIL}</a></p>
  <p class="social"><a class="so-yt" href="https://www.youtube.com/@KhalidMustafaTech" target="_blank" rel="me noopener">YouTube</a><a class="so-tt" href="https://www.tiktok.com/@khalidmustafatech" target="_blank" rel="me noopener">TikTok</a><a class="so-ig" href="https://www.instagram.com/khalidmustafatech/" target="_blank" rel="me noopener">Instagram</a><a class="so-fb" href="https://www.facebook.com/profile.php?id=61598402515198" target="_blank" rel="me noopener">Facebook</a><a class="so-pin" href="https://www.pinterest.com/masterabdullahkhalid/" target="_blank" rel="me noopener">Pinterest</a><a class="so-th" href="https://www.threads.com/@khalidmustafatech" target="_blank" rel="me noopener">Threads</a><a class="so-gh" href="https://github.com/masterabdullahkhalid-oss" target="_blank" rel="me noopener">GitHub</a></p>
  <p>&copy; 2026 Khalid Mustafa Tech. All trademarks belong to their respective owners.</p>
</div></footer>
</body></html>
''')


def maker(up, h, t, links):
    return f'<section class="maker"><img src="{up}assets/portrait.webp" alt="The developer behind Khalid Mustafa Tech" width="172" height="172" loading="lazy"><div><h2>{h}</h2><p>{t}</p><p>{links}</p></div></section>'


STATUS = '<p class="status" id="status" role="status"></p>'

# slug, name, icon/detail slug, one-line description, body, "good to know" notes
APPS = [
 ('qr', 'QR Code Maker & Scanner', 'barcode-scanner', 'Make a QR code for a link, Wi-Fi, phone number, email or contact card, or read one from a photo.', '''
<section class="tool" id="maker"><h2>Make a code</h2>
<label class="field"><span>What is it for?</span><select id="kind"><option value="text">Link or text</option><option value="wifi">Wi-Fi network</option><option value="phone">Phone number</option><option value="email">Email</option><option value="contact">Contact card</option></select></label>
<div id="f-text"><label class="field"><span>Link or text</span><textarea id="qText" style="min-height:90px" placeholder="https://example.com"></textarea></label></div>
<div id="f-wifi" hidden><div class="row"><label class="field"><span>Network name</span><input id="wName" autocomplete="off"></label><label class="field"><span>Password (blank for an open network)</span><input id="wPass" autocomplete="off"></label></div></div>
<div id="f-phone" hidden><label class="field"><span>Phone number</span><input id="qPhone" type="tel" placeholder="+92 300 1234567"></label></div>
<div id="f-email" hidden><div class="row"><label class="field"><span>Email address</span><input id="eTo" type="email" autocomplete="off"></label><label class="field"><span>Subject (optional)</span><input id="eSubject" autocomplete="off"></label></div></div>
<div id="f-contact" hidden><div class="row"><label class="field"><span>Name</span><input id="cName" autocomplete="off"></label><label class="field"><span>Phone</span><input id="cPhone" type="tel" autocomplete="off"></label></div><div class="row"><label class="field"><span>Email (optional)</span><input id="cMail" type="email" autocomplete="off"></label><label class="field"><span>Company (optional)</span><input id="cOrg" autocomplete="off"></label></div></div>
<label class="field" style="max-width:180px"><span>Colour</span><input type="color" id="qColor" value="#000000"></label>
<div class="qr-out" id="qrBox" hidden><canvas id="qr" role="img" aria-label="Your QR code"></canvas></div>
<div class="actions"><button class="btn" type="button" id="savePng" hidden>Save as PNG</button><button class="btn ghost" type="button" id="saveSvg" hidden>Save as SVG</button></div>''' + STATUS + '''</section>
<section class="tool"><h2>Read a code</h2>
<div id="scanTools" hidden><label class="drop" id="scanDrop"><b>Choose a photo of a code</b>or drop it here<input type="file" accept="image/*"></label>
<div class="actions"><button class="btn ghost" type="button" id="camBtn">Scan with camera</button></div><video id="cam" playsinline muted hidden></video></div>
<p class="note" id="scanNo" hidden>This browser has no built-in code reader. Scanning works in Chrome on Android and Mac, or in the Android app.</p>
<p class="status" id="scanStatus" role="status"></p>
<div id="result" hidden><label class="field"><span>Code contents</span><textarea id="resultText" readonly style="min-height:80px"></textarea></label><div class="actions"><button class="btn" type="button" id="copy">Copy</button><a class="btn ghost" id="open" target="_blank" rel="noopener noreferrer">Open link</a></div></div></section>''',
  ['The code itself holds your text. It never expires and has no tracking link.', 'Anyone who scans a Wi-Fi code can read the password.']),
 ('image-to-pdf', 'Image to PDF', 'image-to-pdf', 'Combine photos and scans into one PDF. Your pictures stay on your device.', '''
<section class="tool"><label class="drop" id="drop"><b>Choose pictures</b>or drop them here. JPG, PNG and WebP work.<input type="file" accept="image/*" multiple></label>
<ul class="shots" id="list" aria-label="Pages"></ul>
<div class="row" style="margin-top:18px"><label class="field"><span>Page size</span><select id="size"><option value="a4">A4</option><option value="letter">US Letter</option><option value="fit">Same as picture</option></select></label>
<label class="field"><span>Margin</span><select id="margin"><option value="0">None</option><option value="18" selected>Small</option><option value="36">Large</option></select></label>
<label class="field"><span>Quality</span><select id="quality"><option value="0.92">High</option><option value="0.8" selected>Balanced</option><option value="0.6">Small file</option></select></label>
<label class="field"><span>File name</span><input id="name" value="images"></label></div>
<div class="actions"><button class="btn" type="button" id="make" disabled>Make PDF</button><button class="btn ghost" type="button" id="clear" disabled>Remove all</button></div>''' + STATUS + '</section>',
  ['Very large pictures are reduced to 3000 pixels on the long side.', 'Text recognition, merging and compression are in the Android app.']),
 ('voice-reader', 'Voice Reader', 'voice-reader-ai', 'Listen to any text, with the sentence being read highlighted.', '''
<section class="tool"><label class="field"><span>Text to read</span><textarea id="text" placeholder="Paste an article, a message or your own writing"></textarea></label><div class="reading" id="reading" hidden></div>
<div class="actions"><button class="btn" type="button" id="play">Read aloud</button><button class="btn ghost" type="button" id="pause" disabled>Pause</button><button class="btn ghost" type="button" id="stop" disabled>Stop</button></div>''' + STATUS + '''
<div class="row" style="margin-top:16px"><label class="field"><span>Voice</span><select id="voice"></select></label>
<label class="field"><span>Speed <output id="rateOut">1.0×</output></span><input type="range" id="rate" min="0.5" max="2" step="0.1" value="1"></label>
<label class="field"><span>Pitch <output id="pitchOut">1.0×</output></span><input type="range" id="pitch" min="0.5" max="1.5" step="0.1" value="1"></label></div>
<label class="field"><span>Or open a text file</span><input type="file" id="file" accept=".txt,.md,text/plain"></label></section>''',
  ['The voices come from your browser and device, so the list differs between computers and phones.', 'Some browser voices are online voices. If you choose one, the browser maker receives the text to create the speech.']),
 ('notes', 'Notes', 'noteora-notes', 'Write notes that save as you type, without an account.', '''
<section class="tool split"><div><button class="btn" type="button" id="new">New note</button>
<label class="field" style="margin-top:14px"><span>Search</span><input type="search" id="find"></label><ul class="list" id="list"></ul><p class="note" id="none"></p></div>
<div><label class="field"><span>Note</span><textarea id="note" style="min-height:320px" placeholder="The first line becomes the title"></textarea></label>
<div class="actions"><button class="btn ghost" type="button" id="txt" disabled>Save as text file</button><button class="btn danger" type="button" id="del" disabled>Delete note</button></div>''' + STATUS + '''</div></section>
<section class="tool"><h2>Backup</h2><p class="note" style="margin:0 0 12px">Notes live only in this browser. Clearing its data deletes them. On iPhone, Safari can also remove them if you do not open this page for a while. Save a backup now and then.</p>
<button class="btn ghost" type="button" id="backup">Save backup</button><label class="field" style="margin:16px 0 0"><span>Restore a backup</span><input type="file" id="restore" accept=".json,application/json"></label></section>''',
  ['Notes are not encrypted. Do not keep passwords here, or use this on a shared computer.']),
 ('ledger', 'Ledger', 'ledger-x-360', 'Track the money you give and get, person by person.', '''
<section class="tool"><div class="totals"><div><span>You gave</span><b id="gave"></b></div><div><span>You got</span><b id="got"></b></div><div><span id="netLabel">You will receive</span><b id="net"></b></div></div>
<form id="entry"><div class="row"><label class="field"><span>Type</span><select id="type"><option value="gave">I gave</option><option value="got">I got</option></select></label>
<label class="field"><span>Name</span><input id="name" list="names" autocomplete="off" maxlength="80" required><datalist id="names"></datalist></label>
<label class="field"><span>Amount</span><input id="amount" type="number" inputmode="decimal" min="0.01" step="0.01" required></label></div>
<div class="row"><label class="field"><span>Date</span><input id="date" type="date"></label><label class="field"><span>Note (optional)</span><input id="note" maxlength="200" autocomplete="off"></label></div>
<div class="actions"><button class="btn">Add entry</button></div></form>''' + STATUS + '''</section>
<section class="tool"><h2>Entries</h2><div class="row"><label class="field"><span>Show</span><select id="person"></select></label><label class="field"><span>Currency</span><select id="currency"><option>Rs</option><option>₹</option><option>$</option><option>€</option><option>£</option><option>AED</option><option>SAR</option></select></label></div>
<div class="scroll" id="table"><table><thead><tr><th>Date</th><th>Name</th><th>Note</th><th class="num">You gave</th><th class="num">You got</th><th><span hidden>Delete</span></th></tr></thead><tbody id="rows"></tbody></table></div><p class="note" id="none">No entries yet. Add your first one above.</p></section>
<section class="tool"><h2>Export and backup</h2><p class="note" style="margin:0 0 12px">Entries live only in this browser. Clearing its data deletes them. On iPhone, Safari can also remove them if you do not open this page for a while. Save a backup now and then.</p>
<div class="actions" style="margin-top:0"><button class="btn ghost" type="button" id="csv">Export for Excel (CSV)</button><button class="btn ghost" type="button" id="backup">Save backup</button></div>
<label class="field" style="margin:16px 0 0"><span>Restore a backup</span><input type="file" id="restore" accept=".json,application/json"></label></section>''',
  ['This is a personal record, not accounting or tax software.', 'Entries are not encrypted. Avoid using it on a shared computer.']),
 ('direct-chat', 'Direct Chat Link', 'eyecon-360', 'Start a WhatsApp chat with a number you have not saved.', '''
<section class="tool"><form id="chat"><div class="row"><label class="field" style="flex:0 1 130px"><span>Country code</span><input id="cc" inputmode="numeric" maxlength="5"></label>
<label class="field"><span>Phone number</span><input id="num" type="tel" placeholder="0300 1234567" autocomplete="off"></label></div>
<label class="field"><span>Message (optional)</span><textarea id="msg" style="min-height:90px"></textarea></label>
<p class="note" id="preview" style="overflow-wrap:anywhere"></p>
<div class="actions"><button class="btn" id="go" disabled>Open chat</button><button class="btn ghost" type="button" id="copy" disabled>Copy link</button></div></form>''' + STATUS + '</section>',
  ['This page only builds a standard wa.me link. WhatsApp receives the number and message when you open it.', 'Not affiliated with or endorsed by WhatsApp or Meta.']),
 ('screen-recorder', 'Screen Recorder', 'screen-recorder-pro-x', 'Record your computer screen with sound and your voice.', '''
<section class="tool"><p><label><input type="checkbox" id="sys" checked>Record computer sound when available</label></p><p><label><input type="checkbox" id="mic">Record my microphone</label></p>
<label class="field" style="max-width:260px"><span>Quality</span><select id="quality"><option value="2500000">Small file</option><option value="5000000" selected>Standard</option><option value="10000000">High</option></select></label>
<div class="actions"><button class="btn" type="button" id="start">Start recording</button><button class="btn ghost" type="button" id="pause" disabled>Pause</button><button class="btn danger" type="button" id="stop" disabled>Stop</button></div>''' + STATUS + '''
<div id="done" hidden><video id="video" controls playsinline></video><div class="actions"><button class="btn" type="button" id="save">Save video</button></div></div></section>''',
  ['Works on computers. Phone browsers do not allow screen recording.', 'The recording is held in memory until you save it, so keep long sessions in parts.', 'Ask everyone on a call before you record it.']),
 ('video-to-audio', 'Video to Audio', 'video-to-mp3', 'Take the sound out of a video and trim it.', '''
<section class="tool"><label class="drop" id="drop"><b>Choose a video or audio file</b>or drop it here. Up to 500 MB.<input type="file" accept="video/*,audio/*"></label>''' + STATUS + '''
<div id="edit" hidden><div class="row" style="margin-top:14px"><label class="field"><span>Start (seconds)</span><input type="number" id="from" min="0" step="0.1" value="0"></label><label class="field"><span>End (seconds)</span><input type="number" id="to" min="0" step="0.1"></label></div>
<p><label><input type="checkbox" id="mono">Mono (half the file size)</label></p>
<div class="actions"><button class="btn" type="button" id="save">Save audio</button><button class="btn ghost" type="button" id="preview">Listen first</button></div><audio id="player" controls hidden></audio></div></section>''',
  ['Audio is saved as WAV, which plays everywhere but is larger than MP3. The Android app saves MP3.', 'Use files you own or have permission to convert.']),
 ('water-sort', 'Water Sort', 'water-sort', 'Pour until every tube holds one colour. No timer and nothing to install.', '''
<section class="tool"><div class="gamebar"><span id="level"></span><span id="moves"></span></div><div class="board" id="board"></div>''' + STATUS + '''
<div class="actions" style="justify-content:center"><button class="btn" type="button" id="next" hidden>Next level</button><button class="btn ghost" type="button" id="undo">Undo</button><button class="btn ghost" type="button" id="restart">Restart</button></div>
<p class="note" style="text-align:center"><label><input type="checkbox" id="letters">Show numbers on colours</label></p></section>''',
  ['Tap a tube, then tap where to pour. Colours pour only onto the same colour or into an empty tube.', 'Every level is checked to be solvable. Your progress is saved in this browser.']),
]

names = {}
for f in glob.glob('detail/*.html'):
    names[os.path.basename(f)[:-5]] = html.unescape(re.sub('<[^>]+>', '', re.search(r'<h1>(.*?)</h1>', read(f), re.S).group(1)))
live = set(re.findall(r'href="detail/([\w-]+)\.html"', read('index.html').split('<h2>Coming soon</h2>')[0]))

for slug, name, app, desc, body, notes in APPS:
    where = 'on Google Play' if app in live else 'coming soon to Google Play'
    schema = {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': name, 'description': desc, 'url': f'{BASE}apps/{slug}.html',
              'applicationCategory': 'GameApplication' if slug == 'water-sort' else 'UtilitiesApplication', 'operatingSystem': 'Any',
              'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}, 'publisher': {'@type': 'Organization', 'name': 'Khalid Mustafa Tech'}}
    c = CONTENT[slug]
    guide = '<section class="about"><h2>How to use it</h2><ol>' + ''.join(f'<li>{E(x)}</li>' for x in c['how']) + '</ol>'
    for h, paras in c['sections']:
        guide += f'<h2>{E(h)}</h2>' + ''.join(f'<p>{E(x)}</p>' for x in paras)
    guide += '<h2>Questions</h2>' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in c['faq'])
    title_of = {a[0]: a[1] for a in APPS}
    more = ''.join(f'<li><a href="{r}.html">{E(title_of[r])}</a></li>' for r in c['related'])
    page(f'apps/{slug}.html', c['title'], desc, f'''<div class="tool-head"><img src="../assets/icons/{app}.png" alt="" width="68" height="68"><div><h1>{E(name)}</h1><p>{E(desc)}</p></div></div>
<noscript><p class="tool">This app needs JavaScript. Turn it on in your browser settings and reload the page.</p></noscript>{body}
{guide}<h2>Good to know</h2><ul>{''.join(f'<li>{E(n)}</li>' for n in notes)}</ul>
<p>Read the <a href="../privacy/web-apps.html">web apps privacy policy</a>. Something not working? <a href="../contact.html">Tell us</a>.</p>
<h2>More free tools</h2><ul>{more}<li><a href="index.html">All web apps</a></li></ul></section>
<section class="tool"><h2>{E(names[app])}</h2><p class="note" style="margin:0 0 14px">The Android version, {where}.</p><a class="btn ghost" href="../detail/{app}.html">See the Android app</a></section>
<script src="common.js?v=1"></script><script src="{slug}.js?v={2 if slug in ('voice-reader', 'qr', 'image-to-pdf') else 1}"></script>''', extra='<link rel="stylesheet" href="apps.css?v=2">', schema=schema)


def cards(prefix):
    return ''.join(f'''<a class="card" href="{prefix}{s}.html" style="color:inherit"><img class="icon" src="{'../' if not prefix else ''}assets/icons/{a}.png" alt="" loading="lazy" width="60" height="60"><div class="card-body"><h3>{E(n)}</h3><p class="desc">{E(d)}</p></div></a>''' for s, n, a, d, _, _ in APPS)


page('apps/index.html', 'Free web apps – Khalid Mustafa Tech', 'Free browser apps: QR codes, image to PDF, voice reader, notes, ledger, screen recorder and more. No installation or account.',
     f'<section class="hero"><h1>Free web apps</h1><p>Open one and start. There is nothing to install and no account to make, and your files stay on your device.</p></section><section class="sec"><div class="grid">{cards("")}</div></section>'
     '<section class="policy"><h2>Why use tools that run in the browser?</h2><p>Many free websites ask you to upload a photo or a video, change it on their computer and send it back. You then have to trust them with the file. The tools here work the other way round: the page comes to you, and your own phone or computer does the work. That is also why there is no queue and no account.</p>'
     '<p>The other side of this is that your device sets the limits. A very long video or hundreds of photos can be too much for an old phone, and notes or ledger entries stay in the one browser where you typed them. Each tool explains its limits on its own page and offers a backup where that matters.</p>'
     '<h2>Which tool do you need?</h2><ul><li>Send a form or homework as one file: <a href="image-to-pdf.html">Image to PDF</a>.</li><li>Let guests join your Wi-Fi: <a href="qr.html">QR Code Maker</a>, with a <a href="../guides/wifi-qr-code.html">step by step guide</a>.</li><li>Remember who owes you money: <a href="ledger.html">Ledger</a>.</li><li>Show somebody how a program works: <a href="screen-recorder.html">Screen Recorder</a>.</li><li>Get the sound from a video you made: <a href="video-to-audio.html">Video to Audio</a>.</li><li>Listen instead of reading: <a href="voice-reader.html">Voice Reader</a>.</li></ul>'
     '</section>'
     + maker('../', 'Who makes them', 'Khalid Mustafa Tech is one independent developer who also makes Android apps. Write if a tool does not work or you miss one.', '<a href="../about.html">About</a> &middot; <a href="../contact.html">Contact</a>'))

page('contact.html', 'Contact – Khalid Mustafa Tech', 'How to reach Khalid Mustafa Tech about an app, a web tool, privacy or copyright.', f'''<article class="policy"><h1>Contact</h1>
<p>Write to <a href="mailto:{MAIL}">{MAIL}</a>. English and Urdu are both fine.</p>
<h2>If something does not work</h2><p>Tell us the name of the app or web tool, your phone or computer, the browser or app version, and what you did just before the problem. A screenshot helps. Please do not send passwords or private files.</p>
<h2>Privacy and deleting your data</h2><p>The <a href="privacy/index.html">privacy page</a> lists the policy for every app, with a link to delete your data where an app has one. The web tools keep their data in your own browser, so clearing the site’s data removes it.</p>
<h2>Copyright</h2><p>If you believe a page or an app uses your work without permission, send the address of the page, a description of your work and how to reach you.</p>
<h2>Suggestions</h2><p>Tell us which small job you do again and again. We prefer small tools that do one job well.</p></article>
{maker('', 'Who you are writing to', 'I am the independent developer behind these apps and web tools.', '<a href="about.html">About Khalid Mustafa Tech</a>')}''', up='')

# ---- terms, web app privacy, privacy hub ----
page('terms.html', 'Terms of Use – Khalid Mustafa Tech', 'Terms for the Khalid Mustafa Tech website, web apps and Android apps.', f'''<article class="policy"><h1>Terms of Use</h1><p>Effective date: {TODAY_TEXT}</p>
<p>These terms cover this website, its web apps and the Android apps published by Khalid Mustafa Tech.</p>
<h2>Using the apps</h2><p>You may use the apps for lawful personal or business purposes. Some Android apps have their own licence. Where an open-source licence applies, that licence takes priority over these terms.</p>
<h2>Your content and other people’s rights</h2><p>Save, convert or record only content you own or have permission to use. Follow the rules of the service it comes from. Laws on recording calls and screens differ by place, and you are responsible for getting any consent that is needed.</p>
<h2>Purchases</h2><p>This website does not take payments. Purchases inside an Android app are handled by Google Play, which shows the price before you pay. Refund requests follow Google Play’s refund process. Email us if a purchase does not work and we will help.</p>
<h2>No warranty</h2><p>The apps are provided as they are. We work to keep them reliable, but we cannot promise they will always be available or free of errors. Keep your own backup of anything important. Nothing here limits rights that the law gives you.</p>
<h2>Names and trademarks</h2><p>TikTok, Facebook, Instagram, WhatsApp, X, Reddit, Pinterest, Snapchat, Threads, Likee and other names belong to their owners. Our apps are independent and are not endorsed by them.</p>
<h2>Contact</h2><p>Email <a href="mailto:{MAIL}">{MAIL}</a>.</p></article>''', up='')

page('privacy/web-apps.html', 'Privacy Policy – Web apps', 'How the Khalid Mustafa Tech browser apps handle your data.', f'''<article class="policy"><h1>Web Apps Privacy Policy</h1><p>Developer: Khalid Mustafa Tech<br>Effective date: {UPDATED_TEXT}</p>
<p>This policy covers the apps that run in your browser under <a href="../apps/index.html">Web apps</a>. The Android apps have <a href="index.html">their own policies</a>.</p>
<h2>What stays on your device</h2><p>Pictures, videos, recordings, codes, notes and ledger entries are processed by your browser. We have no server that receives them. Notes, ledger entries, game progress and a few settings are kept in your browser’s local storage until you delete them or clear the site’s data. They are not encrypted.</p>
<h2>Camera, microphone and screen</h2><p>The QR scanner and screen recorder ask your browser for access only when you press their buttons. Recordings and camera pictures are not uploaded.</p>
<h2>Services that receive data</h2><ul><li><strong>GitHub Pages</strong> hosts this site and receives ordinary request details such as your IP address. See <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub’s privacy statement</a>.</li><li><strong>Google Fonts</strong> supplies the typefaces and receives your IP address and browser details. See <a href="https://policies.google.com/privacy">Google’s privacy policy</a>.</li><li><strong>Your browser’s voices.</strong> If you choose an online voice in Voice Reader, the browser maker receives the text being read.</li><li><strong>WhatsApp</strong> receives the number and message when you open a Direct Chat link.</li></ul>
<h2>Ads and tracking</h2><p>The web apps contain no analytics code, and today they show no ads.</p>
<p>The tools are free, and we may add ads from Google AdSense to pay for them. We will change this policy and its date before we do. Ads would then work like this:</p>
<ul><li>Google and other third-party vendors use cookies to show ads based on your earlier visits to this website and other websites.</li><li>Google and its partners may read or place cookies in your browser, or use web beacons, your IP address and other identifiers, to show and measure ads.</li><li>You can turn off personalised ads in <a href="https://myadcenter.google.com/">Google’s ad settings</a>, and those of other vendors at <a href="https://www.aboutads.info/choices/">aboutads.info</a>.</li><li>Visitors in the European Economic Area, the United Kingdom and Switzerland would be asked for consent first.</li><li>Your pictures, videos, notes and ledger entries would still stay on your device and would not be given to advertisers.</li></ul>
<p>Google explains how it uses this information in <a href="https://policies.google.com/technologies/partner-sites">How Google uses information from sites that use its services</a>.</p>
<h2>Children</h2><p>The web apps are not directed to children under 13, and we do not knowingly collect their information.</p>
<h2>Changes and contact</h2><p>We will post changes here with a new date. Questions: <a href="mailto:{MAIL}">{MAIL}</a>.</p></article>''')

package = lambda s: (re.search(r'\b(?:com|km)\.[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*', re.sub('<[^>]+>', ' ', s.split('<main')[-1])) or [None])[0]
RICH = {'all-video-downloader': 'allvideodownloader', 'arrow-game': 'arrowgo', 'arrow-maze-zig-arrow': 'arrowmaze', 'barcode-scanner': 'barcodescanner', 'eyecon-360': 'eyecon360',
        'flashlight-alert': 'flashlight', 'fruit-match-puzzle': 'fruitmatchpuzzle', 'gem-blast-match-3': 'gemblast', 'image-to-pdf': 'alldocs',
        'ledger-x-360': 'ledgerx360', 'noteora-notes': 'noteora', 'pinterest': 'pingrab', 'screen-recorder-pro-x': 'screenrecorder', 'sink-hole-teeter': 'sinkhole', 'snapchat': 'snapgrab',
        'status-saver': 'statussaver', 'threads': 'threadsgrab', 'video-splitter-360': 'videosplitter360', 'video-to-mp3': 'audioextractor360', 'voice-reader-ai': 'voicereader'}
hub = []
for f in sorted(glob.glob('detail/*.html')):
    slug, s = os.path.basename(f)[:-5], read(f)
    pol = re.search(r'\.\./privacy/([\w-]+)\.html', s).group(1)
    better = RICH.get(slug)
    if better and pol == slug:
        shop = re.search(r'details\?id=([\w.]+)', s)   # the Play link is the most reliable package name
        a, b = shop[1] if shop else package(read(f'privacy/{slug}.html')), package(read(f'privacy/{better}.html'))
        if a and b and a.lower() == b.lower():   # only the same app may share a policy
            s, pol = s.replace(f'../privacy/{slug}.html', f'../privacy/{better}.html'), better
        else:
            print('CHECK package mismatch', slug, a, better, b)
    web = next((x for x in APPS if x[2] == slug), None)
    if web and '<!--web-app-->' not in s:
        s = s.replace(f'<a class="btn ghost" href="../privacy/{pol}.html">', f'<!--web-app--><a class="btn" href="../apps/{web[0]}.html">Use in browser</a><a class="btn ghost" href="../privacy/{pol}.html">', 1)
    write(f, s)
    hub.append((names[slug], pol))
for name, pol in [('Blockfall', 'blockfall'), ('Bounce Up', 'bounce-up'), ('Brick Blast', 'brick-blast'), ('Snowboard Rush: Mountain Adventure', 'lato-snowboard'), ('TetraDrop – Blockwave', 'tetradrop-blockwave')]:
    hub.append((name, pol))
rows = ''
for name, pol in sorted(hub, key=lambda x: x[0].lower()):
    gone = f' &middot; <a href="{pol}-delete.html">Delete your data</a>' if os.path.exists(f'privacy/{pol}-delete.html') else ''
    rows += f'<li><a href="{pol}.html">{E(name)}</a>{gone}</li>'
page('privacy/index.html', 'Privacy policies – Khalid Mustafa Tech', 'Privacy policies and data deletion instructions for every Khalid Mustafa Tech app.', f'''<article class="policy"><h1>Privacy policies</h1>
<p>Each app has its own policy, because each one uses different permissions and services.</p><h2>Web apps</h2><ul><li><a href="web-apps.html">All browser apps</a></li></ul><h2>Android apps</h2><ul>{rows}</ul>
<h2>Questions</h2><p>Email <a href="mailto:{MAIL}">{MAIL}</a>. See also the <a href="../terms.html">Terms of Use</a>.</p></article>''')

# ---- homepage ----
CATS = {'games': 'arrow-game arrow-maze-zig-arrow sink-hole-teeter water-sort fruit-match-puzzle gem-blast-match-3',
        'video': 'all-video-downloader vidgrab feedgrab reelgrab liksaver xsaver redgrab threads pinterest snapchat status-saver eyecon-status-saver-360 video-splitter-360 video-to-mp3',
        'privacy': 'keeplock talkkeep-call-recorder'}
cat = {s: c for c, v in CATS.items() for s in v.split()}
s = read('index.html')
if 'id="web-apps"' not in s:
    s = s.replace('<section class="sec" id="live">', f'''<section class="sec" id="web-apps"><div class="sec-head"><span class="dot"></span><h2>Use in your browser</h2><span class="count">{len(APPS)}</span></div><p style="color:var(--muted);margin:-8px 0 18px">Free web apps with nothing to install. Your files stay on your device.</p><div class="grid">{cards("apps/")}</div></section>
<section class="sec" id="live">''', 1)
    chips = ''.join(f'<button type="button" class="btn ghost" data-filter="{k}" aria-pressed="{str(not k).lower()}">{t}</button>' for k, t in [('', 'All'), ('video', 'Video & status'), ('tools', 'Tools'), ('privacy', 'Calls & privacy'), ('games', 'Games')]).replace(' & ', ' &amp; ')
    s = s.replace('<p class="empty" id="searchEmpty"', f'<div class="filters" role="group" aria-label="Filter apps">{chips}</div><p class="empty" id="searchEmpty"', 1)
    s = re.sub(r'<div class="card reveal">(\s*<img class="icon" src="assets/icons/([\w-]+)\.png")', lambda m: f'<div class="card reveal" data-cat="{cat.get(m[2], "tools")}">{m[1]}', s)
    s = s.replace('<div class="featured reveal">', '<div class="featured reveal" data-cat="tools">')
    s = s.replace('100% Free</span>', 'Free to install</span>').replace('data-count="30"', 'data-count="31"')
    s = s.replace('<div class="stat"><b>&#8734;</b><span>More coming</span></div>', f'<div class="stat"><b data-count="{len(APPS)}">0</b><span>Web apps</span></div>')
    s = s.replace('<a class="btn ghost" href="#live">Explore below</a>', '<a class="btn ghost" href="#web-apps">Use in your browser</a>')
    s = s.replace('Find the app you need, install it in a tap, and see what makes each one special.', 'Install them from Google Play, or use the web versions right now.')
    s = s.replace('<nav><a href="https://vidgrabweb.com/apps/">Apps</a>', '<nav><a href="https://vidgrabweb.com/apps/">Apps</a><a href="apps/index.html">Web apps</a>')
    s = s.replace('<p><a href="about.html">About</a> &middot;', '<p><a href="apps/index.html">Web apps</a> &middot; <a href="privacy/index.html">Privacy</a> &middot; <a href="terms.html">Terms</a> &middot; <a href="about.html">About</a> &middot;')
    old = s[s.index("(function(){var q=document.getElementById('appSearch')"):]
    old = old[:old.index('</script>')]
    s = s.replace(old, '''(function(){var q=document.getElementById('appSearch'),cat='';if(!q)return;
var items=[].slice.call(document.querySelectorAll('.grid .card, .featured')),chips=[].slice.call(document.querySelectorAll('[data-filter]')),empty=document.getElementById('searchEmpty');
function apply(){var v=q.value.toLowerCase().trim(),any=false;
 items.forEach(function(el){var m=(!v||el.textContent.toLowerCase().indexOf(v)>-1)&&(!cat||el.dataset.cat===cat);el.hidden=!m;if(m)any=true;});
 document.querySelectorAll('.sec').forEach(function(sec){if(sec.querySelector('.grid, .featured'))sec.hidden=!sec.querySelector('.card:not([hidden]), .featured:not([hidden])');});
 empty.hidden=any;}
q.addEventListener('input',apply);
chips.forEach(function(c){c.addEventListener('click',function(){cat=c.dataset.filter;chips.forEach(function(x){x.setAttribute('aria-pressed',String(x===c));});apply();});});})();
if('serviceWorker'in navigator&&location.protocol==='https:')navigator.serviceWorker.register('sw.js').catch(function(){});
''')

def fix_schema(m):
    data = json.loads(m[2])
    clean = lambda x: {k: clean(v) for k, v in x.items()} if isinstance(x, dict) else [clean(v) for v in x] if isinstance(x, list) else html.unescape(html.unescape(x)) if isinstance(x, str) else x
    data = clean(data)
    if data.get('@type') == 'ItemList' and data.get('name') == 'Android apps by Khalid Mustafa Tech' and not any('image-to-pdf' in i['url'] for i in data['itemListElement']):
        data['itemListElement'].insert(0, {'@type': 'ListItem', 'name': 'AllDocs – PDF & File Toolkit', 'url': BASE + 'detail/image-to-pdf.html'})
        for i, x in enumerate(data['itemListElement'], 1):
            x['position'] = i
    return m[1] + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + m[3]

write('index.html', s)
for f in glob.glob('*.html') + glob.glob('detail/*.html') + glob.glob('best/*.html') + glob.glob('privacy/*.html'):
    s = read(f)
    t = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', fix_schema, s, flags=re.S) if '&amp;' in s or f == 'index.html' else s
    t = t.replace('&amp;amp;', '&amp;').replace('style.css?v=6', 'style.css?v=10')
    write(f, t)

css = read('style.css')
if '.filters' not in css:
    css = css.replace('.site-head nav a:first-child{display:none}', '.site-head nav a:first-child{display:none}.site-head nav{white-space:nowrap}.site-head nav a{margin-left:12px;font-size:13px}.site-head .brand b{display:none}')
    css += '''
/* filters */
.filters{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:14px 0 0}
.filters .btn{min-height:44px;font-family:inherit}
.filters [aria-pressed=true]{border-color:var(--cyan);color:var(--cyan)}
.card[hidden],.featured[hidden],.sec[hidden]{display:none}
'''
    write('style.css', css)

# ---- how-to guides: slug, tool link, button, English, Roman Urdu (title, description, intro, steps, notes) ----
GUIDES = [
 ('image-to-pdf', '../apps/image-to-pdf.html', ('Open Image to PDF', 'Image to PDF kholein'),
  ('How to turn photos into one PDF', 'Combine photos and scans into a single PDF in your browser, free and without uploading them.', 'You can do this in your browser on a phone or computer. The pictures stay on your device.',
   ['Open the Image to PDF web app.', 'Tap “Choose pictures” and select your photos. JPG, PNG and WebP work.', 'Choose the page size, margin and quality.', 'Type a file name, then tap “Make PDF”.'],
   ['For documents, take the photo in good light with the page flat.', 'Choose “Small file” if the PDF must be sent by email.']),
  ('Tasveeron se ek PDF kaise banayein', 'Photos aur scans ko browser mein ek PDF banayein, muft aur upload kiye baghair.', 'Yeh kaam phone ya computer ke browser mein ho jata hai. Tasveerein aap ke device par hi rehti hain.',
   ['Image to PDF web app kholein.', '“Choose pictures” dabayein aur apni tasveerein chunein. JPG, PNG aur WebP chalti hain.', 'Page size, margin aur quality chunein.', 'File ka naam likhein, phir “Make PDF” dabayein.'],
   ['Document ki photo achi roshni mein aur page seedha rakh kar lein.', 'Email karni ho to “Small file” chunein.'])),
 ('wifi-qr-code', '../apps/qr.html', ('Open the QR code maker', 'QR code maker kholein'),
  ('How to make a QR code for your Wi-Fi', 'Make a Wi-Fi QR code so guests can join your network without typing the password.', 'Guests scan the code and join your Wi-Fi without typing the password.',
   ['Open the QR code maker and choose “Wi-Fi network”.', 'Type the network name exactly as it appears on your phone, including capital letters.', 'Type the password. Leave it blank for an open network.', 'Tap “Save as PNG”, then print the code or share it.', 'Test it: open the camera on another phone, point it at the code and tap the message to join.'],
   ['Anyone who scans the code can read the password. Use a guest network if your router has one.', 'If you change the password, make a new code.']),
  ('Wi-Fi ka QR code kaise banayein', 'Wi-Fi ka QR code banayein taake mehman password likhe baghair connect ho jayein.', 'Mehman code scan kar ke password likhe baghair Wi-Fi se connect ho jate hain.',
   ['QR code maker kholein aur “Wi-Fi network” chunein.', 'Network ka naam bilkul waisa likhein jaisa phone par nazar aata hai, bare aur chote huroof samait.', 'Password likhein. Open network ho to khali chhor dein.', '“Save as PNG” dabayein, phir code print ya share karein.', 'Test karein: doosre phone ka camera code par rakhein aur connect hone wala message dabayein.'],
   ['Jo bhi code scan kare woh password parh sakta hai. Router mein guest network ho to woh use karein.', 'Password badlein to naya code banayein.'])),
 ('save-whatsapp-status', '../detail/status-saver.html', ('See the status saver app', 'Status saver app dekhein'),
  ('How to save a WhatsApp status on Android', 'Save a photo or video status you have already viewed to your Android phone.', 'WhatsApp keeps a status on your phone for a short time after you view it. A status saver app copies it to your gallery.',
   ['Open WhatsApp and view the status fully.', 'Open the status saver app.', 'If Android asks, allow access to the WhatsApp status folder.', 'Choose the photo or video and tap save.', 'Find it in your gallery.'],
   ['Ask the person before you share or repost their status.', 'If a status is missing, view it again in WhatsApp and refresh the app.', 'This app is not made by or connected with WhatsApp.']),
  ('Android par WhatsApp status kaise save karein', 'Jo photo ya video status aap dekh chuke hain usay Android phone mein save karein.', 'Status dekhne ke baad WhatsApp usay thori der phone mein rakhta hai. Status saver app usay gallery mein copy karti hai.',
   ['WhatsApp kholein aur status poora dekhein.', 'Status saver app kholein.', 'Android pooche to WhatsApp status folder ki ijazat dein.', 'Photo ya video chunein aur save dabayein.', 'Gallery mein dekh lein.'],
   ['Kisi ka status aage bhejne se pehle us se ijazat lein.', 'Status nazar na aaye to WhatsApp mein dobara dekhein aur app refresh karein.', 'Yeh app WhatsApp ne nahi banayi aur us se koi taluq nahi.'])),
]
cardrow = {'en': '', 'ur': ''}
for slug, link, btn, en, ur in GUIDES:
    for lang, (title, desc, intro, steps, notes), b in (('en', en, btn[0]), ('ur', ur, btn[1])):
        path = f'guides/{slug}{"-urdu" if lang == "ur" else ""}.html'
        other = f'{slug}.html' if lang == 'ur' else f'{slug}-urdu.html'
        code = 'ur-Latn' if lang == 'ur' else 'en'
        alt = f'\n<link rel="alternate" hreflang="en" href="{BASE}guides/{slug}.html"><link rel="alternate" hreflang="ur-Latn" href="{BASE}guides/{slug}-urdu.html">'
        page(path, title, desc, f"""<article class="policy"><p><a href="index.html">&larr; {'Tamam guides' if lang == 'ur' else 'All guides'}</a> &middot; <a href="{other}" hreflang="{'en' if lang == 'ur' else 'ur-Latn'}">{'English' if lang == 'ur' else 'Roman Urdu'}</a></p>
<h1>{E(title)}</h1><p>{E(intro)}</p>
<h2>{'Tareeqa' if lang == 'ur' else 'Steps'}</h2><ol>{''.join(f'<li>{E(x)}</li>' for x in steps)}</ol>
<p><a class="btn" href="{link}">{E(b)}</a></p>
<h2>{'Yaad rakhein' if lang == 'ur' else 'Good to know'}</h2><ul>{''.join(f'<li>{E(x)}</li>' for x in notes)}</ul></article>""", extra=alt, lang=code)
        cardrow[lang] += f'<li><a href="{path[7:]}">{E(title)}</a></li>'
page('guides/index.html', 'How-to guides – Khalid Mustafa Tech', 'Short guides in English and Roman Urdu: photos to PDF, Wi-Fi QR codes and saving a WhatsApp status.', f"""<article class="policy"><h1>How-to guides</h1><h2>English</h2><ul>{cardrow['en']}</ul><h2 lang="ur-Latn">Roman Urdu</h2><ul lang="ur-Latn">{cardrow['ur']}</ul></article>""")
s = read('index.html')
if 'guides/index.html' not in s:
    s = s.replace('<p><a href="apps/index.html">Web apps</a> &middot;', '<p><a href="apps/index.html">Web apps</a> &middot; <a href="guides/index.html">How-to guides</a> &middot;', 1)
    write('index.html', s)

# ---- open-source credits ----
CREDITS = [
 ('AllDocs – PDF & File Toolkit', 'ImageToolbox', 'https://github.com/T8RIN/ImageToolbox', 'Copyright (c) 2026 T8RIN (Malik Mukhametzyanov)', 'Apache'),
 ('Barcode Scanner', 'ZXing', 'https://github.com/zxing/zxing', 'Copyright ZXing authors', 'Apache'),
 ('Brick Blast', 'BrickBreaker', 'https://github.com/gigacycle/BrickBreaker', 'Copyright (c) 2019-2024 Younes Jafari', 'MIT'),
 ('Fruit Match Puzzle', 'juicy-match', 'https://github.com/nativegamestudio/juicy-match', 'Copyright (c) 2022 NatyGames', 'MIT'),
 ('KeepLock', 'AppLock and AppLock-Revived', 'https://github.com/riyadmondol2006/AppLock-Revived', 'Copyright (c) 2023-2025 Pranav Purwar; Copyright (c) 2026 Riyad M', 'MIT'),
 ('Keyloom Keyboard', 'AnySoftKeyboard', 'https://github.com/AnySoftKeyboard/AnySoftKeyboard', 'Copyright 2009 Menny Even-Danan', 'Apache'),
 ('Screen Recorder Pro X', 'RecorderX', 'https://github.com/snap24/RecorderX', 'Copyright 2026 Chinmai H B', 'Apache'),
 ('TetraDrop – Blockwave', 'Falling-block game by fundroid', '', 'Copyright (c) 2021 fundroid', 'MIT')]
MIT = """Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE."""
def credit(app, proj, url, holder, lic):
    src = f'<a href="{url}">{E(proj)}</a>' if url else E(proj)
    name = '<a href="#mit">MIT License</a>' if lic == 'MIT' else '<a href="https://www.apache.org/licenses/LICENSE-2.0">Apache License 2.0</a>'
    return f'<li><strong>{E(app)}</strong> uses {src}. {E(holder)}. {name}.</li>'
page('credits.html', 'Open-source credits – Khalid Mustafa Tech', 'The open-source projects used in Khalid Mustafa Tech apps, with their authors and licences.', f"""<article class="policy"><h1>Open-source credits</h1>
<p>Some of our apps are built on open-source projects. We have changed the original code. We thank the authors, who do not endorse our apps.</p>
<p>This list is not complete. Apps may also use other open-source libraries.</p>
<h2>Projects</h2><ul>{''.join(credit(*c) for c in CREDITS)}</ul>
<h2 id="mit">MIT License</h2>{''.join(f'<p>{E(x)}</p>' for x in MIT.split(chr(10) * 2))}
<h2>Corrections</h2><p>If you are an author and something is missing or wrong, email <a href="mailto:{MAIL}">{MAIL}</a>.</p></article>""", up='')

# ---- sitemap ----
sm = read('sitemap.xml')
for p in ['apps/'] + [f'apps/{a[0]}.html' for a in APPS] + ['terms.html', 'contact.html', 'credits.html', 'privacy/', 'privacy/web-apps.html', 'guides/'] + [f'guides/{g[0]}{x}.html' for g in GUIDES for x in ('', '-urdu')]:
    if f'<loc>{BASE}{p}</loc>' not in sm:
        sm = sm.replace('</urlset>', f'  <url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod><priority>0.8</priority></url>\n</urlset>')
for p in ['apps/', 'contact.html', 'privacy/web-apps.html'] + [f'apps/{a[0]}.html' for a in APPS]:
    sm = re.sub(rf'(<loc>{re.escape(BASE + p)}</loc><lastmod>)[^<]+', rf'\g<1>{UPDATED}', sm)
write('sitemap.xml', sm)
