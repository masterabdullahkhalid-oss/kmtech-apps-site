'use strict';
const synth = window.speechSynthesis;
let voices = [], parts = [], at = 0, run = 0, playing = false;
let current = null, watch = 0;   // current keeps the utterance alive; browsers may drop it before it ends

// Short pieces avoid the cut-off some browsers apply to long speech.
function split(text) {
  const out = [];
  for (const s of text.match(/[^.!?۔؟\n]+[.!?۔؟\n]*\s*|[.!?۔؟\n]+\s*/g) || []) {
    let rest = s;
    while (rest.length > 200) { const cut = rest.lastIndexOf(' ', 200) + 1 || 200; out.push(rest.slice(0, cut)); rest = rest.slice(cut); }
    out.push(rest);
  }
  return out;
}

function loadVoices() {
  voices = synth.getVoices();
  const sel = $('voice'), keep = sel.value || store.read('km.reader.voice', '');
  sel.textContent = '';
  voices.slice().sort((a, b) => a.lang.localeCompare(b.lang)).forEach(v => sel.add(new Option(`${v.lang} · ${v.name}`, v.voiceURI)));
  if (!voices.length) sel.add(new Option('Default voice', ''));
  const lang = voices.find(v => v.voiceURI === keep) || voices.find(v => v.default) || voices[0];
  if (lang) sel.value = lang.voiceURI;
}

function buttons() {
  $('play').disabled = playing; $('pause').disabled = !playing; $('stop').disabled = !parts.length;
  $('play').textContent = parts.length && !playing ? 'Resume' : 'Read aloud';
}

function speak(token) {
  if (token !== run) return;
  if (at >= parts.length) { reset(); return setStatus('Finished.', 'ok'); }
  const box = $('reading'); box.textContent = '';
  const mark = document.createElement('mark'); mark.textContent = parts[at];
  box.append(parts.slice(0, at).join(''), mark, parts.slice(at + 1).join(''));
  box.scrollTop = mark.offsetTop - box.offsetTop - 60;
  setStatus(`Reading part ${at + 1} of ${parts.length}`);
  if (!parts[at].trim()) { at++; return speak(token); }
  const u = new SpeechSynthesisUtterance(parts[at]), v = voices.find(x => x.voiceURI === $('voice').value);
  if (v) { u.voice = v; u.lang = v.lang; }
  u.rate = +$('rate').value; u.pitch = +$('pitch').value;
  let settled = false, started = false, quiet = 0, waited = 0;
  const next = () => { if (settled || token !== run) return; settled = true; clearInterval(watch); at++; speak(token); };
  const fail = () => { if (settled || token !== run) return; settled = true; halt(); setStatus('This voice could not read the text. Choose another voice and press Resume.', 'err'); };
  u.onstart = () => { started = true; };
  u.onend = next;
  u.onerror = e => { if (!['canceled', 'interrupted'].includes(e.error)) fail(); };
  current = u;
  synth.speak(u);
  // Some phones never report the end of a part, or accept a voice and stay silent.
  clearInterval(watch);
  watch = setInterval(() => {
    if (settled || token !== run) return;
    if (synth.speaking || synth.pending) quiet = 0; else quiet++;
    if (started && quiet >= 3) return next();
    if (!started && (quiet >= 6 || ++waited >= 30)) fail();
  }, 500);
}
function halt() { run++; playing = false; clearInterval(watch); current = null; synth.cancel(); buttons(); }
function reset() { halt(); parts = []; at = 0; $('reading').hidden = true; $('text').hidden = false; buttons(); }

$('play').onclick = () => {
  if (!parts.length) {
    parts = split($('text').value); at = 0;
    if (!$('text').value.trim()) { parts = []; return setStatus('Type or paste some text first.', 'err'); }
  }
  playing = true; $('text').hidden = true; $('reading').hidden = false; buttons();
  synth.cancel(); speak(++run);
};
$('pause').onclick = () => { halt(); setStatus('Paused.'); };
$('stop').onclick = () => { reset(); setStatus('Stopped.'); };
$('voice').onchange = () => store.write('km.reader.voice', $('voice').value);
for (const id of ['rate', 'pitch']) $(id).oninput = () => $(id + 'Out').textContent = (+$(id).value).toFixed(1) + '×';
$('file').onchange = async e => {
  const f = e.target.files[0]; if (!f) return;
  reset(); $('text').value = await f.text(); e.target.value = ''; setStatus('Loaded ' + f.name, 'ok');
};
if (synth) { loadVoices(); synth.addEventListener?.('voiceschanged', loadVoices); buttons(); }
else { $('play').disabled = true; setStatus('This browser cannot read text aloud. Try Chrome, Edge or Safari.', 'err'); }
addEventListener('pagehide', () => synth && synth.cancel());
