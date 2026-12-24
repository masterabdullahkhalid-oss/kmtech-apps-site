'use strict';
let rec = null, tracks = [], ctx = null, timer = 0, file = null;
const clock = s => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
const TYPES = ['video/mp4;codecs=avc1.42E01E,mp4a.40.2', 'video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm'];

function cleanup() {
  clearInterval(timer); tracks.forEach(t => t.stop()); tracks = [];
  if (ctx) ctx.close(); ctx = null; rec = null;
  $('start').disabled = false; $('stop').disabled = $('pause').disabled = true; $('pause').textContent = 'Pause';
}

$('start').onclick = async () => {
  $('start').disabled = true; let screen, mic = null, warn = '';
  try { screen = await navigator.mediaDevices.getDisplayMedia({ video: { frameRate: 30 }, audio: $('sys').checked }); }
  catch { $('start').disabled = false; return setStatus('Recording did not start because no screen was shared.', 'err'); }
  tracks.push(...screen.getTracks());
  try {
    if ($('mic').checked) {
      try { mic = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } }); tracks.push(...mic.getTracks()); }
      catch { warn = ' The microphone is blocked, so your voice is not recorded.'; }
    }
    if ($('sys').checked && !screen.getAudioTracks().length) warn += ' The shared screen has no sound.';
    const sources = [screen, mic].filter(s => s && s.getAudioTracks().length);
    const out = new MediaStream(screen.getVideoTracks());
    if (sources.length) {
      ctx = new AudioContext(); const mix = ctx.createMediaStreamDestination();
      sources.forEach(s => ctx.createMediaStreamSource(new MediaStream(s.getAudioTracks())).connect(mix));
      out.addTrack(mix.stream.getAudioTracks()[0]);
    }
    const mimeType = TYPES.find(t => MediaRecorder.isTypeSupported(t)), chunks = [];
    rec = new MediaRecorder(out, { mimeType, videoBitsPerSecond: +$('quality').value });
    const me = rec; let secs = 0;
    me.ondataavailable = e => e.data.size && chunks.push(e.data);
    me.onstop = () => {
      const type = me.mimeType.split(';')[0]; file = new Blob(chunks, { type }); cleanup();
      if (!file.size) return setStatus('Nothing was recorded. Try again.', 'err');
      const v = $('video'); if (v.src) URL.revokeObjectURL(v.src);
      v.src = URL.createObjectURL(file); $('done').hidden = false;
      setStatus(`Recording ready: ${clock(secs)}, ${(file.size / 1048576).toFixed(1)} MB. Save it before you close this page.`, 'ok');
    };
    screen.getVideoTracks()[0].addEventListener('ended', () => me.state !== 'inactive' && me.stop());
    me.start(1000); $('done').hidden = true; $('stop').disabled = $('pause').disabled = false;
    const tick = () => setStatus((me.state === 'paused' ? 'Paused ' : 'Recording ') + clock(secs) + '.' + warn);
    tick(); timer = setInterval(() => { if (me.state === 'recording') secs++; tick(); }, 1000);
  } catch { cleanup(); setStatus('This browser could not start the recorder. Try the latest Chrome, Edge or Firefox.', 'err'); }
};
$('stop').onclick = () => rec && rec.state !== 'inactive' && rec.stop();
$('pause').onclick = () => { if (!rec) return; rec.state === 'paused' ? rec.resume() : rec.pause(); $('pause').textContent = rec.state === 'paused' ? 'Resume' : 'Pause'; };
$('save').onclick = () => file && saveBlob(file, `screen-${stamp()}.${file.type.includes('mp4') ? 'mp4' : 'webm'}`);
addEventListener('beforeunload', e => { if (rec) e.preventDefault(); });
if (!navigator.mediaDevices?.getDisplayMedia || !window.MediaRecorder) {
  $('start').disabled = true; setStatus('Phone browsers cannot record the screen. Open this page on a computer.', 'err');
}
