'use strict';
const KEY = 'km.notes';
let notes = store.read(KEY, []), open = null;
if (!Array.isArray(notes)) notes = [];

const save = () => store.write(KEY, notes);
const title = n => n.text.split('\n').find(l => l.trim())?.trim().slice(0, 60) || 'Empty note';

function list() {
  const q = $('find').value.trim().toLowerCase(), ul = $('list'); ul.textContent = '';
  const hits = notes.filter(n => n.text.toLowerCase().includes(q)).sort((a, b) => b.at - a.at);
  for (const n of hits) {
    const li = document.createElement('li'), b = document.createElement('button'), s = document.createElement('small');
    b.type = 'button'; b.textContent = title(n); b.setAttribute('aria-current', String(n.id === open));
    s.textContent = new Date(n.at).toLocaleDateString(); b.append(s); b.onclick = () => select(n.id);
    li.append(b); ul.append(li);
  }
  $('none').hidden = hits.length > 0;
  $('none').textContent = notes.length ? 'No notes match your search.' : 'No notes yet. Start typing to make one.';
}
function select(id) {
  open = id; const n = notes.find(x => x.id === id);
  $('note').value = n ? n.text : ''; $('del').disabled = $('txt').disabled = !n; list();
}
$('note').oninput = () => {
  let n = notes.find(x => x.id === open);
  if (!n) { n = { id: newId(), text: '', at: 0 }; notes.push(n); open = n.id; $('del').disabled = $('txt').disabled = false; }
  n.text = $('note').value; n.at = Date.now();
  if (save()) setStatus('Saved on this device.', 'ok');
  list();
};
$('new').onclick = () => { select(null); $('note').focus(); setStatus(''); };
$('find').oninput = list;
$('del').onclick = () => {
  const n = notes.find(x => x.id === open);
  if (!n || !confirm(`Delete "${title(n)}"? This cannot be undone.`)) return;
  notes = notes.filter(x => x !== n); save(); select(null); setStatus('Note deleted.');
};
$('txt').onclick = () => { const n = notes.find(x => x.id === open); if (n) saveBlob(new Blob([n.text], { type: 'text/plain;charset=utf-8' }), title(n).replace(/[\\/:*?"<>|]/g, '-') + '.txt'); };
$('backup').onclick = () => saveBlob(new Blob([JSON.stringify({ app: 'km-notes', notes }, null, 1)], { type: 'application/json' }), `notes-backup-${stamp()}.json`);
$('restore').onchange = async e => {
  const f = e.target.files[0]; e.target.value = ''; if (!f) return;
  try {
    const d = JSON.parse(await f.text());
    if (d.app !== 'km-notes' || !Array.isArray(d.notes)) throw 0;
    const map = new Map(notes.map(n => [n.id, n])); let added = 0;
    for (const n of d.notes) if (typeof n.id === 'string' && typeof n.text === 'string' && Number.isFinite(n.at) && (!map.has(n.id) || map.get(n.id).at < n.at)) { map.set(n.id, { id: n.id, text: n.text, at: n.at }); added++; }
    notes = [...map.values()]; save(); select(null); setStatus(`${added} note(s) restored.`, 'ok');
  } catch { setStatus('That file is not a notes backup from this app.', 'err'); }
};
// Another tab may have changed the notes: reload them so neither tab overwrites the other.
addEventListener('storage', e => { if (e.key === KEY) { notes = store.read(KEY, []); if (notes.some(n => n.id === open)) select(open); else list(); } });
select(null);
