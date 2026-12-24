'use strict';
$('cc').value = store.read('km.chat.cc', '92');

function link() {
  let num = $('num').value.trim(), digits = num.replace(/\D/g, '');
  const cc = $('cc').value.replace(/\D/g, '');
  if (num.startsWith('+')) { /* already international */ }
  else if (num.startsWith('00')) digits = digits.slice(2);
  else digits = cc + digits.replace(/^0+/, '');
  if (!/^[1-9]\d{7,14}$/.test(digits)) return null;
  const msg = $('msg').value.trim();
  return 'https://wa.me/' + digits + (msg ? '?text=' + encodeURIComponent(msg) : '');
}
function update() {
  const l = link(); $('copy').disabled = $('go').disabled = !l; $('preview').textContent = l || 'Enter a full number to make the link.';
}
$('chat').oninput = update;
$('cc').onchange = () => store.write('km.chat.cc', $('cc').value.replace(/\D/g, ''));
$('chat').onsubmit = e => { e.preventDefault(); const l = link(); if (l) window.open(l, '_blank', 'noopener'); };
$('copy').onclick = async () => { try { await navigator.clipboard.writeText(link()); setStatus('Link copied.', 'ok'); } catch { setStatus('Copy was blocked. Select the link above and copy it.', 'err'); } };
update();
