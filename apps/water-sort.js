'use strict';
// Written from scratch for the website; shares no code with the Android game.
const COLORS = ['#ff6b6b', '#ffd43b', '#4dabf7', '#51cf66', '#cc8cff', '#ff922b', '#66d9e8', '#f783ac', '#c0eb75', '#ced4da'];
const NAMES = ['red', 'yellow', 'blue', 'green', 'purple', 'orange', 'cyan', 'pink', 'lime', 'grey'], SIZE = 4;
let level = Math.max(1, parseInt(store.read('km.water.level', 1), 10) || 1), tubes = [], start = [], past = [], sel = -1, won = false;

// The same level number always gives the same puzzle.
function random(seed) { return () => { seed = seed + 0x6d2b79f5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const complete = t => t.length === SIZE && t.every(c => c === t[0]);
const solved = s => s.every(t => !t.length || complete(t));
const run = t => { let n = 0; while (n < t.length && t[t.length - 1 - n] === t[t.length - 1]) n++; return n; };
const can = (s, a, b) => a !== b && s[a].length > 0 && s[b].length < SIZE && !complete(s[a]) && (!s[b].length || s[b].at(-1) === s[a].at(-1));
function pour(s, a, b) { const n = Math.min(run(s[a]), SIZE - s[b].length), out = s.map(t => t.slice()); out[b].push(...out[a].splice(-n)); return out; }

// Depth-first check so that no impossible level is ever shown.
function solvable(first) {
  const seen = new Set(), stack = [first];
  while (stack.length && seen.size < 20000) {
    const s = stack.pop(); if (solved(s)) return true;
    const key = s.map(t => t.join(',')).sort().join('|'); if (seen.has(key)) continue; seen.add(key);
    for (let a = 0; a < s.length; a++) for (let b = 0, empty = false; b < s.length; b++) {
      if (!can(s, a, b)) continue;
      if (!s[b].length) { if (empty || run(s[a]) === s[a].length) continue; empty = true; }
      stack.push(pour(s, a, b));
    }
  }
  return false;
}
function build(n) {
  const kinds = Math.min(COLORS.length, 3 + Math.floor(n / 3));
  for (let attempt = 0; ; attempt++) {
    const rnd = random(n * 7919 + attempt * 104729), all = [];
    for (let c = 0; c < kinds; c++) for (let i = 0; i < SIZE; i++) all.push(c);
    for (let i = all.length - 1; i; i--) { const j = Math.floor(rnd() * (i + 1)); [all[i], all[j]] = [all[j], all[i]]; }
    const s = Array.from({ length: kinds + 2 }, (_, i) => all.slice(i * SIZE, i * SIZE + SIZE));
    if (!s.some(complete) && solvable(s)) return s;
  }
}

function render() {
  $('level').textContent = 'Level ' + level; $('moves').textContent = past.length + (past.length === 1 ? ' move' : ' moves');
  const board = $('board'), focus = [...board.children].indexOf(document.activeElement); board.textContent = '';
  tubes.forEach((t, i) => {
    const b = document.createElement('button'); b.type = 'button';
    b.className = 'tube' + (i === sel ? ' sel' : '') + (complete(t) ? ' done' : '');
    b.ariaLabel = `Tube ${i + 1}: ${t.length ? t.map(c => NAMES[c]).reverse().join(', ') + ' from the top' : 'empty'}`; b.ariaPressed = String(i === sel);
    t.forEach(c => { const l = document.createElement('i'); l.style.background = COLORS[c]; if ($('letters').checked) l.textContent = c + 1; b.append(l); });
    b.onclick = () => tap(i); board.append(b);
  });
  if (focus > -1) board.children[focus]?.focus();
  $('undo').disabled = !past.length || won; $('next').hidden = !won;
}
function tap(i) {
  if (won) return;
  if (sel < 0) { if (tubes[i].length && !complete(tubes[i])) sel = i; }
  else if (sel === i) sel = -1;
  else if (can(tubes, sel, i)) {
    past.push(tubes); tubes = pour(tubes, sel, i); sel = -1; won = solved(tubes);
    if (won) { setStatus(`Level ${level} solved in ${past.length} moves.`, 'ok'); store.write('km.water.level', level + 1); }
    else if (!tubes.some((_, a) => tubes.some((_, b) => can(tubes, a, b)))) setStatus('No moves left. Undo or restart the level.', 'err');
    else setStatus('');
  } else sel = tubes[i].length && !complete(tubes[i]) ? i : -1;
  render();
}
function load(n) { level = n; start = build(n); reset(); }
function reset() { tubes = start.map(t => t.slice()); past = []; sel = -1; won = false; setStatus(''); render(); }
$('undo').onclick = () => { tubes = past.pop(); sel = -1; setStatus(''); render(); };
$('restart').onclick = reset;
$('next').onclick = () => load(level + 1);
$('letters').onchange = render;
load(level);
