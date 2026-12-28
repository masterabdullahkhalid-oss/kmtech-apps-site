'use strict';
// QR Code encoder: byte mode, error correction level M, versions 1-40 (ISO/IEC 18004).
const QR = (() => {
  const ECC = [0,10,16,26,18,24,16,18,22,22,26,30,22,22,24,24,28,28,26,26,26,26,28,28,28,28,28,28,28,28,28,28,28,28,28,28,28,28,28,28,28];
  const BLOCKS = [0,1,1,1,2,2,4,4,4,5,5,5,8,9,9,10,10,11,13,14,16,17,17,18,20,21,23,25,26,28,29,31,33,35,37,38,40,43,45,47,49];
  const EXP = [], LOG = [];
  for (let i = 0, x = 1; i < 255; i++) { EXP[i] = x; LOG[x] = i; x = x << 1 ^ (x > 127 ? 0x11d : 0); }
  const mul = (a, b) => a && b ? EXP[(LOG[a] + LOG[b]) % 255] : 0;

  function rawModules(v) {
    let n = (16 * v + 128) * v + 64;
    if (v > 1) { const a = Math.floor(v / 7) + 2; n -= (25 * a - 10) * a - 55; if (v > 6) n -= 36; }
    return n;
  }
  const dataWords = v => (rawModules(v) >> 3) - ECC[v] * BLOCKS[v];

  function remainder(data, degree) {
    const gen = Array(degree).fill(0); gen[degree - 1] = 1;
    for (let i = 0, root = 1; i < degree; i++) {
      for (let j = 0; j < degree; j++) { gen[j] = mul(gen[j], root); if (j + 1 < degree) gen[j] ^= gen[j + 1]; }
      root = mul(root, 2);
    }
    const r = Array(degree).fill(0);
    for (const b of data) { const f = b ^ r.shift(); r.push(0); gen.forEach((g, i) => r[i] ^= mul(g, f)); }
    return r;
  }

  function alignment(v) {
    if (v === 1) return [];
    const n = Math.floor(v / 7) + 2, step = v === 32 ? 26 : Math.ceil((v * 4 + 4) / (n * 2 - 2)) * 2, out = [6];
    for (let p = v * 4 + 10; out.length < n; p -= step) out.splice(1, 0, p);
    return out;
  }

  const MASKS = [(x, y) => (x + y) % 2, (x, y) => y % 2, x => x % 3, (x, y) => (x + y) % 3,
    (x, y) => (Math.floor(x / 3) + Math.floor(y / 2)) % 2, (x, y) => x * y % 2 + x * y % 3,
    (x, y) => (x * y % 2 + x * y % 3) % 2, (x, y) => ((x + y) % 2 + x * y % 3) % 2];

  function penalty(m) {
    const n = m.length; let score = 0, dark = 0;
    for (const at of [(a, b) => m[a][b], (a, b) => m[b][a]]) for (let a = 0; a < n; a++) {
      let run = 0, last = -1, bits = '';
      for (let b = 0; b < n; b++) {
        const c = at(a, b) ? 1 : 0; bits += c;
        if (c === last) { run++; if (run === 5) score += 3; else if (run > 5) score++; } else { last = c; run = 1; }
      }
      for (const p of ['10111010000', '00001011101']) for (let i = bits.indexOf(p); i > -1; i = bits.indexOf(p, i + 1)) score += 40;
    }
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      if (m[y][x]) dark++;
      if (x + 1 < n && y + 1 < n && m[y][x] === m[y][x + 1] && m[y][x] === m[y + 1][x] && m[y][x] === m[y + 1][x + 1]) score += 3;
    }
    return score + Math.floor(Math.abs(dark * 20 - n * n * 10) / (n * n)) * 10;
  }

  function encode(text) {
    const bytes = [...new TextEncoder().encode(text)];
    let v = 1;
    while (v <= 40 && 4 + (v < 10 ? 8 : 16) + bytes.length * 8 > dataWords(v) * 8) v++;
    if (v > 40) throw new Error('That text is too long for a QR code. Shorten it and try again.');
    const bits = [], put = (val, len) => { for (let i = len - 1; i >= 0; i--) bits.push(val >>> i & 1); };
    put(4, 4); put(bytes.length, v < 10 ? 8 : 16); bytes.forEach(b => put(b, 8));
    const cap = dataWords(v) * 8;
    put(0, Math.min(4, cap - bits.length)); put(0, (8 - bits.length % 8) % 8);
    for (let p = 0xec; bits.length < cap; p ^= 0xec ^ 0x11) put(p, 8);
    const data = [];
    for (let i = 0; i < bits.length; i += 8) data.push(parseInt(bits.slice(i, i + 8).join(''), 2));

    const total = rawModules(v) >> 3, nb = BLOCKS[v], shortCount = nb - total % nb, shortLen = Math.floor(total / nb) - ECC[v];
    const blocks = [];
    for (let i = 0, k = 0; i < nb; i++) {
      const d = data.slice(k, k += shortLen + (i < shortCount ? 0 : 1));
      blocks.push({ d, e: remainder(d, ECC[v]) });
    }
    const words = [];
    for (let i = 0; i <= shortLen; i++) for (const b of blocks) if (i < b.d.length) words.push(b.d[i]);
    for (let i = 0; i < ECC[v]; i++) for (const b of blocks) words.push(b.e[i]);

    const n = v * 4 + 17, m = Array.from({ length: n }, () => Array(n).fill(false)), fixed = m.map(r => r.map(() => false));
    const set = (x, y, on) => { if (x >= 0 && y >= 0 && x < n && y < n) { m[y][x] = !!on; fixed[y][x] = true; } };
    for (let i = 0; i < n; i++) { set(6, i, i % 2 === 0); set(i, 6, i % 2 === 0); }
    for (const [cx, cy] of [[3, 3], [n - 4, 3], [3, n - 4]])
      for (let dy = -4; dy <= 4; dy++) for (let dx = -4; dx <= 4; dx++) { const d = Math.max(Math.abs(dx), Math.abs(dy)); set(cx + dx, cy + dy, d !== 2 && d !== 4); }
    const al = alignment(v), last = al.length - 1;
    al.forEach((x, i) => al.forEach((y, j) => {
      if ((i === 0 && j === 0) || (i === 0 && j === last) || (i === last && j === 0)) return;
      for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) set(x + dx, y + dy, Math.max(Math.abs(dx), Math.abs(dy)) !== 1);
    }));
    const format = mask => {
      let r = mask; for (let i = 0; i < 10; i++) r = r << 1 ^ (r >>> 9) * 0x537;   // level M has format bits 00
      const f = (mask << 10 | r) ^ 0x5412, bit = i => f >>> i & 1;
      for (let i = 0; i <= 5; i++) set(8, i, bit(i));
      set(8, 7, bit(6)); set(8, 8, bit(7)); set(7, 8, bit(8));
      for (let i = 9; i < 15; i++) set(14 - i, 8, bit(i));
      for (let i = 0; i < 8; i++) set(n - 1 - i, 8, bit(i));
      for (let i = 8; i < 15; i++) set(8, n - 15 + i, bit(i));
      set(8, n - 8, 1);
    };
    format(0);
    if (v > 6) {
      let r = v; for (let i = 0; i < 12; i++) r = r << 1 ^ (r >>> 11) * 0x1f25;
      const f = v << 12 | r;
      for (let i = 0; i < 18; i++) { const a = n - 11 + i % 3, b = Math.floor(i / 3), on = f >>> i & 1; set(a, b, on); set(b, a, on); }
    }
    let k = 0;
    for (let right = n - 1; right > 0; right -= 2) {
      if (right === 6) right = 5;
      for (let i = 0; i < n; i++) for (const x of [right, right - 1]) {
        const y = (right + 1 & 2) === 0 ? n - 1 - i : i;
        if (!fixed[y][x] && k < words.length * 8) { m[y][x] = !!(words[k >> 3] >>> 7 - (k & 7) & 1); k++; }
      }
    }
    const flip = mask => { for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (!fixed[y][x] && MASKS[mask](x, y) === 0) m[y][x] = !m[y][x]; };
    let best = 0, low = Infinity;
    for (let i = 0; i < 8; i++) { flip(i); format(i); const p = penalty(m); if (p < low) { low = p; best = i; } flip(i); }
    flip(best); format(best);
    return m;
  }
  return { encode };
})();

// ---------- page ----------
const FORMS = {
  text: () => $('qText').value,
  wifi: () => {
    const esc = s => s.replace(/([\\;,":])/g, '\\$1'), pass = $('wPass').value;
    return $('wName').value ? `WIFI:T:${pass ? 'WPA' : 'nopass'};S:${esc($('wName').value)};${pass ? `P:${esc(pass)};` : ''};` : '';
  },
  phone: () => $('qPhone').value.trim() ? 'tel:' + $('qPhone').value.replace(/[^\d+]/g, '') : '',
  email: () => {
    const to = $('eTo').value.trim(), subject = $('eSubject').value.trim();
    return to ? 'mailto:' + to + (subject ? '?subject=' + encodeURIComponent(subject) : '') : '';
  },
  contact: () => {
    const esc = s => s.trim().replace(/([\\;,])/g, '\\$1'), name = esc($('cName').value);
    if (!name) return '';
    const line = (key, v) => v ? key + ':' + v + '\n' : '';
    return `BEGIN:VCARD\nVERSION:3.0\nN:${name};;;;\nFN:${name}\n${line('TEL', $('cPhone').value.replace(/[^\d+]/g, ''))}${line('EMAIL', esc($('cMail').value))}${line('ORG', esc($('cOrg').value))}END:VCARD`;
  }
};
let current = '', grid = null;

// Contrast with white, from 1 to 21. Below 4 many phones fail to read the code.
function contrast(hex) {
  const [r, g, b] = [1, 3, 5].map(i => { const c = parseInt(hex.slice(i, i + 2), 16) / 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
  return 1.05 / (0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05);
}

function draw() {
  const kind = $('kind').value;
  for (const k in FORMS) $('f-' + k).hidden = k !== kind;
  current = FORMS[kind]();
  $('qrBox').hidden = $('savePng').hidden = $('saveSvg').hidden = !current;
  setStatus('');
  if (!current) return;
  try {
    const m = grid = QR.encode(current), scale = Math.max(4, Math.ceil(1000 / (m.length + 8))), c = $('qr'), size = (m.length + 8) * scale;
    c.width = c.height = size;
    const g = c.getContext('2d');
    g.fillStyle = '#fff'; g.fillRect(0, 0, size, size); g.fillStyle = $('qColor').value;
    m.forEach((r, y) => r.forEach((on, x) => on && g.fillRect((x + 4) * scale, (y + 4) * scale, scale, scale)));
    if (contrast($('qColor').value) < 4) setStatus('This colour is light, so some phones may not read the code. A darker one is safer.', 'err');
  } catch (e) { $('qrBox').hidden = $('savePng').hidden = $('saveSvg').hidden = true; setStatus(e.message, 'err'); }
}
$('maker').addEventListener('input', draw);
$('savePng').onclick = () => $('qr').toBlob(b => saveBlob(b, 'qr-code.png'));
$('saveSvg').onclick = () => {
  const n = grid.length + 8, path = grid.map((r, y) => r.map((on, x) => on ? `M${x + 4} ${y + 4}h1v1h-1z` : '').join('')).join('');
  saveBlob(new Blob([`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${n} ${n}" shape-rendering="crispEdges"><path fill="#fff" d="M0 0h${n}v${n}H0z"/><path fill="${$('qColor').value}" d="${path}"/></svg>`], { type: 'image/svg+xml' }), 'qr-code.svg');
};

// Scanner uses the browser's own detector, so images and camera frames stay on the device.
let detector = null, stream = null;
const say = (t, k) => { $('scanStatus').textContent = t; $('scanStatus').className = 'status' + (k ? ' ' + k : ''); };
function show(value) {
  $('result').hidden = false; $('resultText').value = value;
  const web = /^https?:\/\//i.test(value);
  $('open').hidden = !web; if (web) $('open').href = value; else $('open').removeAttribute('href');
  say('Code found. Check the address before you open it.', 'ok');
}
function stop() { if (stream) stream.getTracks().forEach(t => t.stop()); stream = null; $('cam').hidden = true; $('camBtn').textContent = 'Scan with camera'; }
$('camBtn').onclick = async () => {
  if (stream) return stop();
  try { stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } }); }
  catch { return say('The camera could not be opened. Allow camera access for this page, then try again.', 'err'); }
  const v = $('cam'); v.srcObject = stream; v.hidden = false; await v.play();
  $('camBtn').textContent = 'Stop camera'; say('Point the camera at a code.');
  while (stream) {
    try { const hit = await detector.detect(v); if (hit.length) { stop(); show(hit[0].rawValue); break; } } catch { /* frame not ready */ }
    await new Promise(r => setTimeout(r, 200));
  }
};
dropZone($('scanDrop'), async ([file]) => {
  try {
    const hit = await detector.detect(await createImageBitmap(file));
    hit.length ? show(hit[0].rawValue) : say('No code found in that picture. Try a sharper or closer photo.', 'err');
  } catch { say('That file could not be read as a picture.', 'err'); }
});
$('copy').onclick = async () => { try { await navigator.clipboard.writeText($('resultText').value); say('Copied.', 'ok'); } catch { $('resultText').select(); say('Press Ctrl+C to copy the selected text.'); } };
(async () => {
  try { if ('BarcodeDetector' in window && (await BarcodeDetector.getSupportedFormats()).length) detector = new BarcodeDetector(); } catch { /* unsupported */ }
  $('scanTools').hidden = !detector; $('scanNo').hidden = !!detector;
})();
addEventListener('pagehide', stop);
draw();
