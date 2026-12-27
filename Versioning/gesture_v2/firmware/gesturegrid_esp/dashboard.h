const char PAGE[] PROGMEM = R"HTML(
<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#070909"><title>GestureGrid</title>
<style>
:root{color-scheme:dark;--line:rgba(207,228,216,.12);--text:#edf4ef;--muted:#91a098}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;min-height:100dvh;display:flex;flex-direction:column;align-items:center;padding:28px 16px;
 background:radial-gradient(circle at 50% 38%,rgba(145,242,180,.055),transparent 24rem),#070909;color:var(--text);font-family:"Avenir Next","Segoe UI",sans-serif}
h1{margin:0;font-size:20px;letter-spacing:.24em;text-align:center}
h1::after{content:"";display:block;width:28px;height:2px;margin:10px auto 0;background:#91f2b4;box-shadow:0 0 12px #91f2b4}
.controls{margin:auto;display:grid;grid-template-columns:repeat(2,minmax(130px,232px));gap:14px;padding:14px;border:1px solid var(--line);border-radius:22px;background:rgba(12,16,14,.78);box-shadow:0 24px 60px rgba(0,0,0,.38)}
button{height:128px;border:1px solid var(--line);border-radius:14px;background:#151a18;color:#77847e;font-family:inherit;font-size:28px;font-weight:800;letter-spacing:.08em;cursor:pointer;transition:.18s}
button:active{transform:scale(.975)}
button.on.active{color:#07120b;background:linear-gradient(145deg,#b1ffc8,#3ac97a);box-shadow:0 14px 34px rgba(58,201,122,.24)}
button.off.active{color:#180807;background:linear-gradient(145deg,#ff9e96,#db5148);box-shadow:0 14px 34px rgba(219,81,72,.22)}
footer{align-self:flex-end;display:flex;align-items:center;gap:10px;color:var(--muted);font-size:13px}
#dot{width:9px;height:9px;border-radius:50%;background:var(--text)}
strong{padding:10px 14px;border:1px solid var(--line);border-radius:9px;background:#151a18;color:var(--text)}
@media(max-width:420px){.controls{grid-template-columns:min(100%,300px)}button{height:104px}}
.controls{width:min(100%,600px);grid-template-columns:1fr 1fr}
button{width:100%;height:clamp(130px,22vh,180px);font-size:34px}
#pin{margin-top:32px;width:min(100%,320px);padding:16px;font-size:22px;letter-spacing:.3em;text-align:center;color:var(--text);background:#151a18;border:2px solid var(--line);border-radius:14px;outline:none;transition:.18s}
#pin::placeholder{font-size:14px;color:var(--muted)}
#pin:focus{border-color:#91f2b4;box-shadow:0 0 0 4px rgba(145,242,180,.15)}
#msg{margin:10px 0 0;font-size:13px;color:var(--muted)}
@media(max-width:420px){.controls{grid-template-columns:1fr}button{height:120px}}
.controls{margin:24px auto 0;width:min(100%,600px);grid-template-columns:1fr 1fr}
button{height:120px;font-size:22px}
.controls button.active{color:#07120b;background:linear-gradient(145deg,#b1ffc8,#3ac97a)}
.all{display:grid;grid-template-columns:1fr 1fr;gap:14px;width:min(100%,600px);margin:14px auto auto}
.all button{height:64px;font-size:16px;color:var(--text)}
@media(max-width:420px){.controls{grid-template-columns:1fr 1fr}button{height:100px}}
</style></head><body>
<h1>GESTUREGRID</h1>
<input id="pin" type="password" inputmode="numeric" placeholder="ENTER PIN" aria-label="PIN" autocomplete="off">
<p id="msg" role="status">Enter PIN to unlock</p>
<div class="controls"></div>
<div class="all"><button data-all="1">ALL ON</button><button data-all="0">ALL OFF</button></div>
<footer><span id="dot"></span>Clients <strong id="clients">0</strong></footer>
<script>
const msg = document.getElementById('msg');
const pin = document.getElementById('pin');
pin.value = localStorage.getItem('pin') || '';
const scanned = new URLSearchParams(location.hash.slice(1)).get('pin');
if (scanned) {
  pin.value = scanned;
  localStorage.setItem('pin', scanned);
  history.replaceState(null, '', location.pathname);
}
pin.onkeydown = e => { if (e.key === 'Enter') pin.blur(); };
pin.onchange = () => { localStorage.setItem('pin', pin.value); api('/api/status'); };
const NAMES = ['LIGHT', 'OUTPUT 2', 'OUTPUT 3', 'OUTPUT 4'];
const keys = NAMES.map((n, i) => {
  const b = document.createElement('button');
  b.textContent = n;
  b.onclick = () => api('/api/toggle?ch=' + i, 'POST');
  document.querySelector('.controls').appendChild(b);
  return b;
});
document.querySelectorAll('[data-all]').forEach(b => b.onclick = () => api('/api/all?on=' + b.dataset.all, 'POST'));
const dot = document.getElementById('dot'), clients = document.getElementById('clients');
async function api(path, method = 'GET') {
  try {
    const r = await fetch(path, {method, headers: {'X-Pin': pin.value}});
    pin.style.borderColor = r.ok ? '#3ac97a' : '#db5148';
    msg.textContent = r.ok ? 'Unlocked' : r.status === 429 ? 'Too many tries. Wait 30 seconds' : pin.value ? 'Wrong PIN' : 'Enter PIN to unlock';
    if (!r.ok) { keys.forEach(k => k.classList.remove('active')); dot.style.background = '#efd36b'; return; }
    const d = await r.json();
    keys.forEach((k, i) => k.classList.toggle('active', !!d.states[i]));
    dot.style.background = '#91f2b4';
    clients.textContent = d.activeClients;
  } catch { msg.textContent = 'Not connected'; dot.style.background = '#edf4ef'; clients.textContent = '—'; }
}
api('/api/status'); setInterval(() => api('/api/status'), 1000);
</script></body></html>
)HTML";
