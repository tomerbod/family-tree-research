// Check the built page in headless Chrome: JavaScript errors, boxes drawn, overlapping boxes; optional screenshot.
// usage: node check_page.mjs <page.html> [screenshot.png] [--width 1400]
// With a screenshot path it writes three images: <name>.png (tree), <name>-records.png (records tab), <name>-phone.png.
// Needs Node 22+ (built-in WebSocket) and Google Chrome or Chromium. Set CHROME=/path/to/chrome if it is not found.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const args = process.argv.slice(2);
const wi = args.indexOf('--width');
const width = wi >= 0 ? Number(args.splice(wi, 2)[1]) : 1400;
const [file, shot] = args;
if (!file) { console.error('usage: node check_page.mjs <page.html> [screenshot.png] [--width 1400]'); process.exit(2); }

const candidates = [process.env.CHROME,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'].filter(Boolean);
const chrome = candidates.find(p => fs.existsSync(p));
if (!chrome) { console.error('Chrome not found; set CHROME=/path/to/chrome'); process.exit(2); }

const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'tree-check-'));
const proc = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--no-first-run', '--disable-gpu', 'about:blank'], { stdio: 'ignore' });
let port;
for (let i = 0; i < 100 && !port; i++) {
  await new Promise(r => setTimeout(r, 100));
  try { port = fs.readFileSync(path.join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch {}
}
if (!port) { proc.kill(); console.error('Chrome did not start'); process.exit(2); }

const url = 'file://' + path.resolve(file);
const tab = await (await fetch(`http://127.0.0.1:${port}/json/new?${encodeURIComponent('about:blank')}`, { method: 'PUT' })).json();
const ws = new WebSocket(tab.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r, { once: true }));
let id = 0; const pend = new Map(); const errs = [];
ws.addEventListener('message', e => {
  const m = JSON.parse(e.data);
  if (m.method === 'Runtime.exceptionThrown') errs.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errs.push('console.error: ' + m.params.args.map(a => a.value ?? a.description).join(' '));
  if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); }
});
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async x => (await send('Runtime.evaluate', { expression: x, returnByValue: true })).result?.result?.value;

await send('Runtime.enable'); await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width, height: 1000, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url });
await new Promise(r => setTimeout(r, 2500));

const report = await ev(`(() => {
  const L = window.__treeLayout; if (!L) return { fatal: 'no __treeLayout: the tree script did not run' };
  const ids = Object.keys(L.x), boxes = ids.map(k => ({ k, x: L.x[k], g: L.gen[k] })), over = [];
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++)
    if (boxes[i].g === boxes[j].g && Math.abs(boxes[i].x - boxes[j].x) < L.W + 4) over.push(boxes[i].k + ' / ' + boxes[j].k);
  return { nodes: document.querySelectorAll('#tree-svg .node').length, people: ids.length, overlaps: over,
           records: document.querySelectorAll('#panel-records .card').length, pageScrollsSideways: document.documentElement.scrollWidth > innerWidth + 1 };
})()`);
console.log(JSON.stringify(report, null, 1));

// Extended view (brothers and sisters drawn beside each ancestor): no two boxes may overlap
const extReport = await ev(`(() => {
  const btn = document.getElementById('ext-btn'); if (!btn || btn.hidden) return null;
  if (btn.getAttribute('aria-pressed') !== 'true') btn.click();
  const b = window.__treeLayout.boxes || [], over = [];
  for (let i = 0; i < b.length; i++) for (let j = i + 1; j < b.length; j++) {
    const p = b[i], q = b[j];
    if (p[0] < q[0] + q[2] - 0.5 && q[0] < p[0] + p[2] - 0.5 && p[1] < q[1] + q[3] - 0.5 && q[1] < p[1] + p[3] - 0.5) over.push(i + '/' + j);
  }
  return { extended: window.__treeLayout.extended, boxes: b.length, siblingBoxes: document.querySelectorAll('#tree-svg .sbox').length, overlaps: over };
})()`);
if (extReport) console.log('extended view:', JSON.stringify(extReport));
if (shot && extReport) {
  const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true });
  fs.writeFileSync(shot.replace(/\.png$/i, '') + '-extended.png', Buffer.from(r.result.data, 'base64'));
}
await ev(`(() => { const b = document.getElementById('ext-btn'); if (b && b.getAttribute('aria-pressed') === 'true') b.click(); })()`);
// Pedigree collapse: clicking each copy of a shared ancestor highlights that copy's own path,
// and a proof-path step in a Records card selects that person on that path in the tree.
const interact = await ev(`(() => {
  const fails = [], byPerson = {};
  document.querySelectorAll('#tree-svg .node[data-box]').forEach(n => (byPerson[n.dataset.person] = byPerson[n.dataset.person] || []).push(n));
  const shared = Object.keys(byPerson).filter(k => byPerson[k].length > 1);
  shared.forEach(person => byPerson[person].forEach(n => {
    n.dispatchEvent(new MouseEvent('click', { bubbles: true }));
    if (!n.classList.contains('on-path')) fails.push(person + ' box ' + n.dataset.box + ': clicked box not on the highlighted path');
    byPerson[person].forEach(o => { if (o !== n && o.classList.contains('on-path')) fails.push(person + ' box ' + n.dataset.box + ': another copy (box ' + o.dataset.box + ') highlighted instead'); });
    const on = document.querySelector('#detail .proof-path button.on');
    if (on && on.dataset.box !== n.dataset.box) fails.push(person + ' box ' + n.dataset.box + ': detail marks path of box ' + on.dataset.box);
  }));
  let recordSteps = 0;
  const btn = [...document.querySelectorAll('#panel-records .proof-path button[data-person]')].find(b => b.closest('.card') && b.dataset.person !== b.closest('.card').id.slice(4));
  if (btn) {
    recordSteps = 1;
    document.getElementById('tab-records').click();
    btn.click();
    const node = document.querySelector('#tree-svg .node[data-box="' + btn.dataset.box + '"]');
    if (document.getElementById('panel-tree').hidden) fails.push('Records proof step did not switch to the tree');
    if (!node || !node.classList.contains('sel') || !node.classList.contains('on-path')) fails.push('Records proof step ' + btn.dataset.person + ' did not select box ' + btn.dataset.box);
    document.getElementById('tab-tree').click();
  }
  return { sharedPeople: shared.length, recordSteps, fails };
})()`);
console.log('interaction:', JSON.stringify(interact));
errs.forEach(e => console.log('JS ERROR', String(e).slice(0, 400)));

// phone width: the page itself must not scroll sideways (the tree box scrolls on its own)
await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
await new Promise(r => setTimeout(r, 600));
const phone = await ev('document.documentElement.scrollWidth > innerWidth + 1');
console.log('phone width scrolls sideways:', phone);

if (shot) {
  const snap = async (out, w, mobile) => {
    await send('Emulation.setDeviceMetricsOverride', { width: w, height: 1000, deviceScaleFactor: 1, mobile });
    await new Promise(r => setTimeout(r, 600));
    const h = await ev('Math.min(document.documentElement.scrollHeight, 12000)');
    const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, y: 0, width: w, height: h, scale: 1 } });
    fs.writeFileSync(out, Buffer.from(r.result.data, 'base64'));
    console.log('screenshot', out);
  };
  const stem = shot.replace(/\.png$/i, '');
  await ev('document.getElementById("tab-tree").click()');
  await snap(shot, width, false);
  await snap(stem + '-phone.png', 390, true);
  await ev('document.getElementById("tab-records").click()');
  await snap(stem + '-records.png', width, false);
  await ev('document.getElementById("tab-tree").click()');
}
ws.close();
await new Promise(r => { proc.once('exit', r); proc.kill(); setTimeout(r, 3000); });
try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch {}
const bad = !report || report.fatal || errs.length || report.overlaps?.length || report.nodes !== report.people || phone || extReport?.overlaps?.length || !interact || interact.fails.length;
process.exit(bad ? 1 : 0);
