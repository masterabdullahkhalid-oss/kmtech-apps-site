'use strict';
let audio = null, name = 'audio', busy = 0;

dropZone($('drop'), async ([f]) => {
  const job = ++busy; audio = null; $('edit').hidden = true;
  if (f.size > 500 * 1048576) return setStatus('That file is over 500 MB, which is too large for a browser. Use a shorter video.', 'err');
  setStatus('Reading the sound from ' + f.name + '…');
  try {
    const ctx = new OfflineAudioContext(1, 1, 44100), out = await ctx.decodeAudioData(await f.arrayBuffer());
    if (job !== busy) return;
    audio = out; name = f.name.replace(/\.[^.]+$/, '');
    $('from').max = $('to').max = $('to').value = audio.duration.toFixed(1); $('from').value = '0';
    $('edit').hidden = false; $('player').hidden = true;
    setStatus(`Ready: ${audio.duration.toFixed(1)} seconds of sound.`, 'ok');
  } catch { if (job === busy) setStatus('No sound could be read from this file. It may be silent or in a format this browser does not support.', 'err'); }
});

function wav(buf, from, to, mono) {
  const rate = buf.sampleRate, a = Math.floor(from * rate), n = Math.min(buf.length, Math.floor(to * rate)) - a;
  const src = Array.from({ length: Math.min(2, buf.numberOfChannels) }, (_, c) => buf.getChannelData(c)), ch = mono ? 1 : src.length;
  const d = new DataView(new ArrayBuffer(44 + n * ch * 2)), str = (o, s) => [...s].forEach((c, i) => d.setUint8(o + i, c.charCodeAt(0)));
  str(0, 'RIFF'); d.setUint32(4, 36 + n * ch * 2, true); str(8, 'WAVEfmt '); d.setUint32(16, 16, true); d.setUint16(20, 1, true); d.setUint16(22, ch, true);
  d.setUint32(24, rate, true); d.setUint32(28, rate * ch * 2, true); d.setUint16(32, ch * 2, true); d.setUint16(34, 16, true); str(36, 'data'); d.setUint32(40, n * ch * 2, true);
  for (let i = 0, o = 44; i < n; i++) for (let c = 0; c < ch; c++, o += 2) {
    const s = mono && src.length > 1 ? (src[0][a + i] + src[1][a + i]) / 2 : src[c][a + i];
    d.setInt16(o, Math.max(-1, Math.min(1, s)) * 32767, true);
  }
  return new Blob([d.buffer], { type: 'audio/wav' });
}
function make() {
  const from = +$('from').value, to = Math.min(+$('to').value, audio.duration);
  if (!(from >= 0 && to > from)) { setStatus('The end time must be later than the start time.', 'err'); return null; }
  return wav(audio, from, to, $('mono').checked);
}
$('preview').onclick = () => { const b = make(); if (!b) return; const p = $('player'); if (p.src) URL.revokeObjectURL(p.src); p.src = URL.createObjectURL(b); p.hidden = false; p.play().catch(() => {}); };
$('save').onclick = () => { const b = make(); if (b) { saveBlob(b, name + '.wav'); setStatus(`Audio saved (${(b.size / 1048576).toFixed(1)} MB).`, 'ok'); } };
