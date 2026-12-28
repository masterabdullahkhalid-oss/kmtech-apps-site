'use strict';
let pages = [];   // {url, img, turn}, turn counts quarter turns to the right

function render() {
  const list = $('list'); list.textContent = '';
  pages.forEach((p, i) => {
    const li = document.createElement('li'), img = new Image(), bar = document.createElement('div');
    img.src = p.url; img.alt = 'Page ' + (i + 1); if (p.turn) img.style.transform = `rotate(${p.turn * 90}deg)`;
    const btn = (label, text, off, fn) => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'mini'; b.textContent = text; b.ariaLabel = label + ' page ' + (i + 1); b.disabled = off; b.onclick = fn;
      bar.append(b);
    };
    const move = d => () => { [pages[i], pages[i + d]] = [pages[i + d], pages[i]]; render(); };
    btn('Move earlier', '←', i === 0, move(-1));
    btn('Move later', '→', i === pages.length - 1, move(1));
    btn('Turn', '↻', false, () => { p.turn = (p.turn + 1) % 4; render(); list.children[i].querySelectorAll('button')[2].focus(); });
    btn('Remove', '✕', false, () => { URL.revokeObjectURL(p.url); pages.splice(i, 1); render(); });
    li.append(img, bar); list.append(li);
  });
  $('make').disabled = $('clear').disabled = !pages.length;
}

dropZone($('drop'), async files => {
  let bad = 0;
  for (const f of files) {
    const url = URL.createObjectURL(f), img = new Image();
    img.src = url;
    try { await img.decode(); pages.push({ url, img, turn: 0 }); } catch { URL.revokeObjectURL(url); bad++; }
  }
  render();
  setStatus(bad ? `${bad} file(s) could not be opened as pictures. Use JPG, PNG or WebP.` : `${pages.length} page(s) ready.`, bad ? 'err' : '');
});

function toJpeg({ img, turn }, quality) {
  const k = Math.min(1, 3000 / Math.max(img.naturalWidth, img.naturalHeight)), c = document.createElement('canvas');
  const w = Math.max(1, Math.round(img.naturalWidth * k)), h = Math.max(1, Math.round(img.naturalHeight * k));
  c.width = turn % 2 ? h : w; c.height = turn % 2 ? w : h;
  const g = c.getContext('2d');
  g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.translate(c.width / 2, c.height / 2); g.rotate(turn * Math.PI / 2); g.drawImage(img, -w / 2, -h / 2, w, h);
  return new Promise((ok, no) => c.toBlob(async b => b ? ok({ w: c.width, h: c.height, data: new Uint8Array(await b.arrayBuffer()) }) : no(new Error('encode')), 'image/jpeg', quality));
}

// Writes a plain PDF 1.4 file with one JPEG per page.
async function buildPdf(items, size, margin, quality, progress) {
  const enc = new TextEncoder(), parts = [], offsets = []; let pos = 0;
  const put = x => { const b = typeof x === 'string' ? enc.encode(x) : x; parts.push(b); pos += b.length; };
  const obj = (id, head, stream) => {
    offsets[id] = pos; put(`${id} 0 obj\n${head}\n`);
    if (stream) { put('stream\n'); put(stream); put('\nendstream\n'); }
    put('endobj\n');
  };
  put('%PDF-1.4\n%');
  put(new Uint8Array([0xe2, 0xe3, 0xcf, 0xd3, 10]));
  obj(1, '<< /Type /Catalog /Pages 2 0 R >>');
  obj(2, `<< /Type /Pages /Count ${items.length} /Kids [${items.map((_, i) => 3 + i * 3 + ' 0 R').join(' ')}] >>`);
  for (let i = 0; i < items.length; i++) {
    progress(i + 1);
    const j = await toJpeg(items[i], quality), id = 3 + i * 3;
    let W, H;
    if (size === 'fit') { const k = Math.min(1, 1190 / Math.max(j.w, j.h)); W = j.w * k + margin * 2; H = j.h * k + margin * 2; }
    else { [W, H] = size === 'letter' ? [612, 792] : [595.28, 841.89]; if (j.w > j.h) [W, H] = [H, W]; }
    const s = Math.min((W - margin * 2) / j.w, (H - margin * 2) / j.h), w = j.w * s, h = j.h * s;
    const draw = enc.encode(`q ${w.toFixed(2)} 0 0 ${h.toFixed(2)} ${((W - w) / 2).toFixed(2)} ${((H - h) / 2).toFixed(2)} cm /I Do Q`);
    obj(id, `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W.toFixed(2)} ${H.toFixed(2)}] /Resources << /XObject << /I ${id + 2} 0 R >> >> /Contents ${id + 1} 0 R >>`);
    obj(id + 1, `<< /Length ${draw.length} >>`, draw);
    obj(id + 2, `<< /Type /XObject /Subtype /Image /Width ${j.w} /Height ${j.h} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${j.data.length} >>`, j.data);
  }
  const start = pos, count = 3 + items.length * 3;
  put(`xref\n0 ${count}\n0000000000 65535 f \n` + offsets.slice(1).map(o => String(o).padStart(10, '0') + ' 00000 n \n').join(''));
  put(`trailer\n<< /Size ${count} /Root 1 0 R >>\nstartxref\n${start}\n%%EOF\n`);
  return new Blob(parts, { type: 'application/pdf' });
}

$('make').onclick = async () => {
  $('make').disabled = true;
  try {
    const pdf = await buildPdf(pages, $('size').value, +$('margin').value, +$('quality').value, n => setStatus(`Adding page ${n} of ${pages.length}…`));
    const name = ($('name').value.trim() || 'images').replace(/[\\/:*?"<>|]/g, '-').replace(/\.pdf$/i, '');
    saveBlob(pdf, name + '.pdf');
    setStatus(`PDF saved (${(pdf.size / 1048576).toFixed(1)} MB).`, 'ok');
  } catch { setStatus('The PDF could not be made. Try fewer or smaller pictures.', 'err'); }
  $('make').disabled = !pages.length;
};
$('clear').onclick = () => { pages.forEach(p => URL.revokeObjectURL(p.url)); pages = []; render(); setStatus(''); };
render();
