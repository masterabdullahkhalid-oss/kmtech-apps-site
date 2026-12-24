'use strict';
// Small helpers shared by every browser app. Nothing here sends data anywhere.
const $ = id => document.getElementById(id);

function setStatus(text, kind) {
  const s = $('status');
  s.textContent = text || '';
  s.className = 'status' + (kind ? ' ' + kind : '');
}

function saveBlob(blob, name) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}

function dropZone(label, onFiles) {
  const input = label.querySelector('input');
  input.addEventListener('change', () => {
    const files = [...input.files];
    input.value = '';
    if (files.length) onFiles(files);
  });
  for (const t of ['dragenter', 'dragover']) label.addEventListener(t, e => { e.preventDefault(); label.classList.add('over'); });
  for (const t of ['dragleave', 'drop']) label.addEventListener(t, () => label.classList.remove('over'));
  label.addEventListener('drop', e => { e.preventDefault(); if (e.dataTransfer.files.length) onFiles([...e.dataTransfer.files]); });
}

const store = {
  read(key, fallback) {
    try { const v = JSON.parse(localStorage.getItem(key)); return v === null ? fallback : v; } catch { return fallback; }
  },
  write(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); return true; }
    catch { setStatus('This browser could not save your data. Free some space or leave private mode.', 'err'); return false; }
  }
};

const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
const stamp = () => new Date().toISOString().slice(0, 10);

if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('../sw.js').catch(() => {});
