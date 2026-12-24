'use strict';
const KEY = 'km.ledger', CUR = 'km.ledger.currency';
let rows = store.read(KEY, []);   // amounts are whole hundredths, so totals never drift
if (!Array.isArray(rows)) rows = [];
$('currency').value = store.read(CUR, 'Rs');
$('date').value = stamp();

const money = n => `${n < 0 ? '−' : ''}${$('currency').value} ${(Math.abs(n) / 100).toLocaleString('en', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
const save = () => store.write(KEY, rows);
const shown = () => { const p = $('person').value; return rows.filter(r => !p || r.name === p).sort((a, b) => b.date.localeCompare(a.date) || b.at - a.at); };

function render() {
  const sel = $('person'), keep = sel.value, names = [...new Set(rows.map(r => r.name))].sort((a, b) => a.localeCompare(b));
  sel.textContent = ''; sel.add(new Option('Everyone', '')); names.forEach(n => sel.add(new Option(n, n)));
  sel.value = names.includes(keep) ? keep : '';
  $('names').textContent = ''; names.forEach(n => $('names').append(new Option(n, n)));
  const list = shown(), sum = t => list.filter(r => r.type === t).reduce((a, r) => a + r.amount, 0), gave = sum('gave'), got = sum('got');
  $('gave').textContent = money(gave); $('got').textContent = money(got);
  $('net').textContent = money(gave - got); $('net').className = gave >= got ? 'in' : 'out';
  $('netLabel').textContent = gave >= got ? 'You will receive' : 'You will pay'; if (gave < got) $('net').textContent = money(got - gave);
  const body = $('rows'); body.textContent = '';
  for (const r of list) {
    const tr = body.insertRow(), cell = (t, c) => { const d = tr.insertCell(); d.textContent = t; if (c) d.className = c; };
    cell(r.date); cell(r.name); cell(r.note || '—');
    cell(r.type === 'gave' ? money(r.amount) : '', 'num out'); cell(r.type === 'got' ? money(r.amount) : '', 'num in');
    const b = document.createElement('button'); b.type = 'button'; b.className = 'mini'; b.textContent = '✕'; b.ariaLabel = `Delete entry for ${r.name}, ${r.date}`;
    b.onclick = () => { if (confirm(`Delete this entry for ${r.name} (${money(r.amount)})?`)) { rows = rows.filter(x => x !== r); save(); render(); } };
    tr.insertCell().append(b);
  }
  $('table').hidden = !list.length; $('none').hidden = !!list.length;
}

$('entry').onsubmit = e => {
  e.preventDefault();
  const name = $('name').value.trim(), amount = Math.round(parseFloat($('amount').value) * 100);
  if (!name) return setStatus('Enter a name.', 'err');
  if (!(amount > 0) || amount > 1e14) return setStatus('Enter an amount above zero.', 'err');
  rows.push({ id: newId(), name, amount, type: $('type').value, note: $('note').value.trim(), date: $('date').value || stamp(), at: Date.now() });
  if (save()) setStatus('Entry saved on this device.', 'ok');
  $('amount').value = $('note').value = ''; render(); $('amount').focus();
};
$('person').onchange = render;
$('currency').onchange = () => { store.write(CUR, $('currency').value); render(); };

$('csv').onclick = () => {
  // A leading apostrophe stops spreadsheet programs from running a cell as a formula.
  const q = v => { v = String(v); if (/^[=+\-@\t]/.test(v)) v = "'" + v; return '"' + v.replace(/"/g, '""') + '"'; };
  const lines = [['Date', 'Name', 'Note', 'You gave', 'You got'].map(q).join(',')];
  for (const r of shown()) lines.push([q(r.date), q(r.name), q(r.note), r.type === 'gave' ? (r.amount / 100).toFixed(2) : '', r.type === 'got' ? (r.amount / 100).toFixed(2) : ''].join(','));
  saveBlob(new Blob(['\ufeff' + lines.join('\r\n')], { type: 'text/csv;charset=utf-8' }), `ledger-${stamp()}.csv`);
};
$('backup').onclick = () => saveBlob(new Blob([JSON.stringify({ app: 'km-ledger', rows }, null, 1)], { type: 'application/json' }), `ledger-backup-${stamp()}.json`);
$('restore').onchange = async e => {
  const f = e.target.files[0]; e.target.value = ''; if (!f) return;
  try {
    const d = JSON.parse(await f.text());
    if (d.app !== 'km-ledger' || !Array.isArray(d.rows)) throw 0;
    const have = new Set(rows.map(r => r.id));
    const add = d.rows.filter(r => r && typeof r.id === 'string' && !have.has(r.id) && typeof r.name === 'string' && Number.isInteger(r.amount) && r.amount > 0 && ['gave', 'got'].includes(r.type) && /^\d{4}-\d\d-\d\d$/.test(r.date))
      .map(r => ({ id: r.id, name: r.name, amount: r.amount, type: r.type, note: String(r.note || ''), date: r.date, at: +r.at || 0 }));
    rows.push(...add); save(); render(); setStatus(`${add.length} entries restored.`, 'ok');
  } catch { setStatus('That file is not a ledger backup from this app.', 'err'); }
};
addEventListener('storage', e => { if (e.key === KEY) { rows = store.read(KEY, []); render(); } });
render();
