import os
import uuid
import json
from datetime import datetime, timezone
from flask import Flask, request, jsonify, render_template_string

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, template_folder=os.path.join(BASE_DIR, 'templates'),
                      static_folder=os.path.join(BASE_DIR, 'static'))

WORD_BANK = [
    {"id":"cat",      "word":"cat",      "ipa":"kæt",     "hint":"k-æ-t",          "level":1},
    {"id":"ship",     "word":"ship",     "ipa":"ʃɪp",     "hint":"sh-i-p",         "level":1},
    {"id":"moon",     "word":"moon",     "ipa":"muːn",    "hint":"m-oo-n",         "level":1},
    {"id":"bird",     "word":"bird",     "ipa":"bɜːrd",   "hint":"b-er-d",         "level":2},
    {"id":"think",    "word":"think",    "ipa":"θɪŋk",    "hint":"th-i-ng-k",      "level":2},
    {"id":"choose",   "word":"choose",   "ipa":"tʃuːz",   "hint":"ch-oo-z",        "level":2},
    {"id":"through",  "word":"through",  "ipa":"θruː",    "hint":"th-r-oo",        "level":3},
    {"id":"pleasure", "word":"pleasure", "ipa":"ˈplɛʒər", "hint":"pl-e-zh-er",     "level":3},
    {"id":"strength", "word":"strength", "ipa":"strɛŋθ",  "hint":"s-t-r-e-ng-th",  "level":4},
    {"id":"rural",    "word":"rural",    "ipa":"ˈrʊərəl", "hint":"r-oor-er-l",     "level":4},
    {"id":"squirrel", "word":"squirrel", "ipa":"ˈskwɪrəl","hint":"sk-w-i-r-er-l",  "level":5},
    {"id":"world",    "word":"world",    "ipa":"wɜːrld",  "hint":"w-er-l-d",       "level":5},
]

SESSIONS = {}
LEADERBOARD = [
    {"rank":1,"player_name":"Nova","score":4200,"level_reached":5,"combo_max":18,"accuracy":0.94,"date":"2024-09-12"},
    {"rank":2,"player_name":"Echo","score":3100,"level_reached":4,"combo_max":12,"accuracy":0.88,"date":"2024-09-10"},
    {"rank":3,"player_name":"Vex", "score":2050,"level_reached":3,"combo_max":9, "accuracy":0.81,"date":"2024-09-08"},
]
ADMIN_KEY = "phonemepilot-admin"


@app.route("/")
def index():
    return render_template_string(INDEX_HTML)


@app.route("/api/words")
def api_words():
    import random
    try:
        level = int(request.args.get("level", 1))
    except ValueError:
        level = 1
    level = max(1, min(5, level))
    pool = [w for w in WORD_BANK if w["level"] <= level]
    batch = random.sample(pool, min(8, len(pool)))
    while len(batch) < 8 and pool:
        batch.append(random.choice(pool))
    return jsonify({"words": batch})


@app.route("/api/word/<slug>")
def api_word(slug):
    for w in WORD_BANK:
        if w["id"] == slug:
            return jsonify(w)
    return jsonify({"error": "not found"}), 404


@app.route("/api/session/start", methods=["POST"])
def session_start():
    data = request.get_json(force=True, silent=True) or {}
    name = (data.get("player_name") or "Pilot").strip()[:20] or "Pilot"
    sid = uuid.uuid4().hex
    sess = {
        "session_id": sid,
        "player_name": name,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "score": 0, "level_reached": 1, "words_typed": 0,
        "accuracy": 0.0, "combo_max": 0, "ended_at": None,
    }
    SESSIONS[sid] = sess
    return jsonify(sess)


@app.route("/api/session/<session_id>/score", methods=["POST"])
def session_score(session_id):
    sess = SESSIONS.get(session_id)
    if not sess:
        return jsonify({"error": "session not found"}), 404
    data = request.get_json(force=True, silent=True) or {}
    sess["score"] = int(data.get("score", 0))
    sess["level_reached"] = int(data.get("level_reached", 1))
    sess["words_typed"] = int(data.get("words_typed", 0))
    sess["accuracy"] = float(data.get("accuracy", 0.0))
    sess["combo_max"] = int(data.get("combo_max", 0))
    sess["ended_at"] = datetime.now(timezone.utc).isoformat()

    entry = {
        "player_name": sess["player_name"],
        "score": sess["score"],
        "level_reached": sess["level_reached"],
        "combo_max": sess["combo_max"],
        "accuracy": sess["accuracy"],
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }
    LEADERBOARD.append(entry)
    LEADERBOARD.sort(key=lambda e: e["score"], reverse=True)
    del LEADERBOARD[20:]
    rank = None
    for i, e in enumerate(LEADERBOARD, 1):
        e["rank"] = i
        if e is entry:
            rank = i
    entered = entry in LEADERBOARD
    return jsonify({"rank": rank, "entered_leaderboard": entered, "session": sess})


@app.route("/api/leaderboard")
def api_leaderboard():
    for i, e in enumerate(LEADERBOARD, 1):
        e["rank"] = i
    return jsonify({"entries": LEADERBOARD})


@app.route("/api/leaderboard/<int:rank>", methods=["DELETE"])
def del_lb(rank):
    if request.headers.get("X-Admin-Key") != ADMIN_KEY:
        return jsonify({"error": "forbidden"}), 403
    if rank < 1 or rank > len(LEADERBOARD):
        return jsonify({"error": "not found"}), 404
    removed = LEADERBOARD.pop(rank - 1)
    return jsonify({"deleted": True, "entry": removed})


INDEX_HTML = r"""<!doctype html>
<html lang="en" data-bs-theme="dark">
<head>
<meta charset="utf-8"/>
<title>🚀 PhonemePilot</title>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Orbitron:wght@500;700;900&display=swap" rel="stylesheet">
<style>
:root{
  --bg:#05060f; --surface:#0e1130; --surface2:#161a45;
  --accent:#7c5cff; --accent2:#22d3ee; --danger:#ff4d6d;
  --text:#e9ecff; --muted:#8b8fb7; --good:#3ddc97; --bad:#ff4d6d;
}
*{box-sizing:border-box}
html,body{height:100%;margin:0}
body{
  font-family:'Inter',sans-serif;color:var(--text);
  background:radial-gradient(ellipse at top,#1a1148 0%,#05060f 60%) fixed;
  overflow-x:hidden;
}
body::before{
  content:"";position:fixed;inset:0;z-index:-1;
  background-image:
    radial-gradient(2px 2px at 20px 30px,#fff,transparent),
    radial-gradient(1px 1px at 80px 120px,#fff,transparent),
    radial-gradient(1.5px 1.5px at 200px 80px,#8ad,transparent),
    radial-gradient(1px 1px at 300px 250px,#fff,transparent),
    radial-gradient(2px 2px at 450px 180px,#fef,transparent),
    radial-gradient(1px 1px at 600px 320px,#fff,transparent);
  background-size:700px 500px;
  opacity:.55;animation:starscroll 60s linear infinite;
}
@keyframes starscroll{from{background-position:0 0}to{background-position:0 500px}}
.brand{font-family:'Orbitron',sans-serif;font-weight:900;letter-spacing:2px;
  background:linear-gradient(90deg,#7c5cff,#22d3ee);-webkit-background-clip:text;color:transparent}
.navbar{backdrop-filter:blur(12px);background:rgba(10,12,40,.7)!important;border-bottom:1px solid #2a2f6b}
.btn-neon{
  background:linear-gradient(90deg,var(--accent),var(--accent2));
  border:none;color:#fff;font-weight:700;letter-spacing:1px;
  box-shadow:0 6px 24px rgba(124,92,255,.4);transition:all .2s ease;
}
.btn-neon:hover{transform:translateY(-2px);box-shadow:0 10px 32px rgba(124,92,255,.6);color:#fff}
.btn-danger-neon{background:linear-gradient(90deg,#ff4d6d,#ff8a3d);border:none;color:#fff;font-weight:700}
.card-glass{
  background:rgba(20,24,70,.55);border:1px solid #2a2f6b;border-radius:18px;
  box-shadow:0 12px 40px rgba(0,0,0,.5);backdrop-filter:blur(8px);
}
.hero-title{font-family:'Orbitron',sans-serif;font-weight:900;font-size:clamp(2rem,5vw,3.6rem);
  background:linear-gradient(90deg,#fff,#7c5cff 50%,#22d3ee);-webkit-background-clip:text;color:transparent;}
.star{cursor:pointer;font-size:2rem;color:#3a3f7b;transition:all .15s ease}
.star.active{color:#ffd166;text-shadow:0 0 12px #ffd166}
.star:hover{transform:scale(1.15)}
#gameCanvas{background:#03040c;border:2px solid #2a2f6b;border-radius:14px;display:block;margin:0 auto;
  box-shadow:0 0 60px rgba(124,92,255,.25) inset, 0 12px 40px rgba(0,0,0,.6)}
.hud{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;margin:.6rem auto 0;max-width:800px;font-family:'Orbitron',sans-serif}
.hud .chip{background:rgba(20,24,70,.7);border:1px solid #2a2f6b;border-radius:10px;padding:.4rem .8rem}
.combo{background:linear-gradient(90deg,#ff4d6d,#ffd166)!important;color:#000;font-weight:900}
#ipaInput{
  font-family:'Fira Code',monospace;font-size:1.5rem;text-align:center;
  background:rgba(10,12,40,.8);border:2px solid var(--accent);color:#fff;border-radius:12px;
  letter-spacing:3px;padding:.6rem;
}
#ipaInput:focus{outline:none;box-shadow:0 0 0 4px rgba(124,92,255,.35);border-color:var(--accent2)}
table.lb{width:100%}
table.lb th{cursor:pointer;user-select:none;color:var(--accent2)}
table.lb tr.me{background:linear-gradient(90deg,rgba(255,209,102,.25),transparent)!important;font-weight:700}
table.lb tbody tr:hover{background:rgba(124,92,255,.1)}
.modal-content{background:var(--surface);border:1px solid #2a2f6b}
.kbd{background:#1f2454;border:1px solid #3a3f7b;border-radius:6px;padding:1px 8px;font-family:monospace}
.shield{display:inline-block;width:18px;height:18px;border-radius:50%;
  background:radial-gradient(circle at 30% 30%,#22d3ee,#1a3a8a);
  margin-right:6px;box-shadow:0 0 10px #22d3ee}
.shield.dead{background:#222;box-shadow:none;opacity:.4}
.fade{animation:fadein .35s ease}
@keyframes fadein{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
footer{color:var(--muted);text-align:center;padding:1.5rem;font-size:.9rem}
</style>
</head>
<body>

<nav class="navbar navbar-expand-lg sticky-top">
  <div class="container">
    <a class="navbar-brand brand fs-3" href="#" onclick="showView('menu');return false;">🚀 PHONEMEPILOT</a>
    <span class="text-muted small me-auto ms-3" id="viewLabel">MENU</span>
    <div class="d-flex gap-2">
      <button class="btn btn-neon btn-sm" id="navPlay" onclick="navPlay()">PLAY</button>
      <button class="btn btn-outline-info btn-sm" onclick="showView('leaderboard')">LEADERBOARD</button>
      <button class="btn btn-outline-light btn-sm" data-bs-toggle="modal" data-bs-target="#howToModal">HOW TO PLAY</button>
    </div>
  </div>
</nav>

<main class="container py-4">

  <!-- MENU VIEW -->
  <section id="view-menu" class="fade">
    <div class="text-center my-4">
      <h1 class="hero-title">Type IPA. Survive. Repeat.</h1>
      <p class="text-muted lead">Pilot your ship through waves of falling words. Transcribe their phonemes before they crash.</p>
    </div>
    <div class="card card-glass p-4 mx-auto" style="max-width:560px">
      <label class="form-label text-info">PILOT CALLSIGN</label>
      <input id="playerName" maxlength="20" class="form-control form-control-lg mb-3" placeholder="Enter your name" value="Pilot">
      <label class="form-label text-info">DIFFICULTY</label>
      <div id="stars" class="d-flex justify-content-center gap-2 mb-2">
        <span class="star" data-l="1">★</span><span class="star" data-l="2">★</span>
        <span class="star" data-l="3">★</span><span class="star" data-l="4">★</span>
        <span class="star" data-l="5">★</span>
      </div>
      <div class="text-center mb-4 text-muted" id="diffLabel">Cadet</div>
      <button class="btn btn-neon btn-lg w-100" onclick="launch()"><i class="bi bi-rocket-takeoff-fill"></i> LAUNCH MISSION</button>
    </div>
  </section>

  <!-- GAME VIEW -->
  <section id="view-game" style="display:none" class="fade">
    <div class="hud">
      <div class="chip">SCORE <span id="hudScore" class="text-warning">0</span></div>
      <div class="chip">LVL <span id="hudLevel" class="text-info">1</span></div>
      <div class="chip">WAVE <span id="hudWave" class="text-info">1</span></div>
      <div class="chip combo" id="hudComboBox" style="display:none">x<span id="hudCombo">1</span></div>
      <div class="chip">
        <span id="shields"><span class="shield"></span><span class="shield"></span><span class="shield"></span></span>
      </div>
    </div>
    <canvas id="gameCanvas" width="800" height="500"></canvas>
    <div class="mx-auto mt-3" style="max-width:800px">
      <div class="d-flex gap-2">
        <input id="ipaInput" class="form-control" autocomplete="off" placeholder="type IPA here…">
        <button class="btn btn-outline-warning" id="hintBtn" title="Hint (-50)">💡</button>
      </div>
      <div class="text-center text-muted mt-2 small">
        <span class="kbd">Tab</span> cycle target · <span class="kbd">Enter</span> fire · <span class="kbd">Esc</span> abort
      </div>
    </div>
  </section>

  <!-- LEADERBOARD VIEW -->
  <section id="view-leaderboard" style="display:none" class="fade">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h2 class="brand mb-0"><i class="bi bi-trophy-fill text-warning"></i> LEADERBOARD</h2>
      <button class="btn btn-neon" onclick="showView('menu')">PLAY AGAIN</button>
    </div>
    <div class="text-muted mb-2" id="lbCount"></div>
    <div class="card card-glass p-3">
      <table class="lb table table-dark table-borderless align-middle">
        <thead><tr>
          <th>#</th><th>Pilot</th>
          <th data-sort="score">Score ▼</th>
          <th data-sort="level_reached">Lvl</th>
          <th data-sort="combo_max">Combo</th>
          <th data-sort="accuracy">Accuracy</th>
          <th>Date</th>
        </tr></thead>
        <tbody id="lbBody"></tbody>
      </table>
    </div>
  </section>
</main>

<!-- GAME OVER MODAL -->
<div class="modal fade" id="gameOverModal" tabindex="-1">
  <div class="modal-dialog modal-dialog-centered">
    <div class="modal-content card-glass">
      <div class="modal-header border-0"><h3 class="brand m-0">MISSION OVER</h3></div>
      <div class="modal-body">
        <div class="row text-center g-3">
          <div class="col-6"><div class="text-muted small">SCORE</div><div class="fs-3 text-warning" id="goScore">0</div></div>
          <div class="col-6"><div class="text-muted small">LEVEL</div><div class="fs-3 text-info" id="goLevel">1</div></div>
          <div class="col-4"><div class="text-muted small">WORDS</div><div class="fs-5" id="goWords">0</div></div>
          <div class="col-4"><div class="text-muted small">ACCURACY</div><div class="fs-5" id="goAcc">0%</div></div>
          <div class="col-4"><div class="text-muted small">MAX COMBO</div><div class="fs-5" id="goCombo">0</div></div>
        </div>
        <div class="text-center mt-3 fs-5" id="goRank"></div>
      </div>
      <div class="modal-footer border-0">
        <button class="btn btn-outline-info" data-bs-dismiss="modal" onclick="showView('leaderboard')">VIEW LEADERBOARD</button>
        <button class="btn btn-neon" data-bs-dismiss="modal" onclick="showView('menu')">PLAY AGAIN</button>
      </div>
    </div>
  </div>
</div>

<!-- HOW TO MODAL -->
<div class="modal fade" id="howToModal" tabindex="-1">
  <div class="modal-dialog modal-lg modal-dialog-centered">
    <div class="modal-content card-glass">
      <div class="modal-header border-0"><h3 class="brand m-0">HOW TO PLAY</h3></div>
      <div class="modal-body">
        <p>Words fall from space. Type their <b>IPA transcription</b> exactly to blast them. Three crashes and your ship explodes.</p>
        <h5 class="text-info">IPA Primer</h5>
        <table class="table table-dark table-sm">
          <tr><td>æ</td><td>c<b>a</b>t</td><td>ɪ</td><td>sh<b>i</b>p</td><td>uː</td><td>m<b>oo</b>n</td></tr>
          <tr><td>ɜː</td><td>b<b>ir</b>d</td><td>θ</td><td><b>th</b>ink</td><td>ʃ</td><td><b>sh</b>ip</td></tr>
          <tr><td>tʃ</td><td><b>ch</b>oose</td><td>ʒ</td><td>plea<b>s</b>ure</td><td>ŋ</td><td>thi<b>ng</b></td></tr>
          <tr><td>ə</td><td>sof<b>a</b></td></tr>
        </table>
        <h5 class="text-info">Controls</h5>
        <ul>
          <li><span class="kbd">Type</span> matches characters in green. <span class="kbd">Enter</span> destroys the word when complete.</li>
          <li><span class="kbd">Tab</span> cycles to the next-lowest word.</li>
          <li><span class="kbd">💡 Hint</span> shows breakdown (-50 points).</li>
        </ul>
        <h5 class="text-info">Scoring</h5>
        <p>Base 100 × difficulty + combo bonus. Chain words without a miss to grow your multiplier!</p>
      </div>
      <div class="modal-footer border-0"><button class="btn btn-neon" data-bs-dismiss="modal">GOT IT</button></div>
    </div>
  </div>
</div>

<footer>PhonemePilot · made with 💜 + IPA</footer>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script>
// ==================== STATE ====================
const DIFF=["","Cadet","Pilot","Ace","Commander","Legend"];
let state = {
  view:'menu', level:1, sessionId:null, playerName:'Pilot',
  running:false, paused:false,
  words:[], pool:[], targetIdx:-1, input:'',
  score:0, combo:0, comboMax:0, wave:1, shields:3,
  wordsTyped:0, keysCorrect:0, keysTotal:0,
  hintTimer:0, hintWord:null,
  stars:[], lastSpawn:0, spawnInterval:2500, fallSpeed:0.5,
  explosions:[], shake:0,
};

// ==================== VIEW ====================
function showView(v){
  state.view=v;
  if(v!=='game' && state.running) endGame(true);
  ['menu','game','leaderboard'].forEach(x=>{
    document.getElementById('view-'+x).style.display = x===v?'':'none';
  });
  document.getElementById('viewLabel').textContent = v.toUpperCase();
  const np = document.getElementById('navPlay');
  if(v==='game'){ np.textContent='ABORT'; np.classList.remove('btn-neon'); np.classList.add('btn-danger-neon'); }
  else { np.textContent='PLAY'; np.classList.add('btn-neon'); np.classList.remove('btn-danger-neon'); }
  if(v==='leaderboard') loadLeaderboard();
  if(v==='menu') { setStars(state.level); }
}
function navPlay(){
  if(state.view==='game'){ endGame(true); showView('menu'); }
  else showView('menu');
}

// ==================== MENU ====================
function setStars(n){
  state.level=n;
  document.querySelectorAll('#stars .star').forEach(s=>{
    s.classList.toggle('active', parseInt(s.dataset.l)<=n);
  });
  document.getElementById('diffLabel').textContent = DIFF[n];
}
document.querySelectorAll('#stars .star').forEach(s=>{
  s.addEventListener('click',()=>setStars(parseInt(s.dataset.l)));
});
setStars(1);

async function launch(){
  const name = document.getElementById('playerName').value.trim()||'Pilot';
  state.playerName=name;
  const r = await fetch('/api/session/start',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({player_name:name})});
  const d = await r.json();
  state.sessionId = d.session_id;
  await startGame();
}

// ==================== GAME ====================
async function fetchWords(){
  const r = await fetch('/api/words?level='+state.level);
  const d = await r.json();
  state.pool = state.pool.concat(d.words);
}

async function startGame(){
  Object.assign(state,{
    running:true, paused:false, words:[], pool:[], targetIdx:-1, input:'',
    score:0, combo:0, comboMax:0, wave:1, shields:3,
    wordsTyped:0, keysCorrect:0, keysTotal:0,
    hintTimer:0, hintWord:null, lastSpawn:performance.now(),
    spawnInterval:2400, fallSpeed:0.55, explosions:[], shake:0,
  });
  initStars();
  await fetchWords();
  showView('game');
  document.getElementById('ipaInput').value='';
  document.getElementById('ipaInput').focus();
  updateHUD();
  requestAnimationFrame(loop);
}

function initStars(){
  state.stars=[];
  for(let i=0;i<80;i++){
    state.stars.push({x:Math.random()*800,y:Math.random()*500,s:Math.random()*1.5+.3,v:Math.random()*.6+.2});
  }
}

function spawnWord(){
  if(state.pool.length<2) fetchWords();
  if(!state.pool.length) return;
  const w = state.pool.shift();
  state.words.push({
    ...w, x: 60+Math.random()*680, y:-30,
    typed:0, dead:false, id:Math.random()
  });
  if(state.targetIdx<0) selectTarget();
}

function selectTarget(){
  let best=-1, bestY=-Infinity;
  state.words.forEach((w,i)=>{ if(!w.dead && w.y>bestY){ bestY=w.y; best=i; } });
  state.targetIdx=best;
  state.input='';
  document.getElementById('ipaInput').value='';
}

function cycleTarget(){
  if(!state.words.length) return;
  const sorted = state.words.map((w,i)=>({w,i})).filter(o=>!o.w.dead).sort((a,b)=>b.w.y-a.w.y);
  if(!sorted.length) return;
  const cur = sorted.findIndex(o=>o.i===state.targetIdx);
  state.targetIdx = sorted[(cur+1)%sorted.length].i;
  state.input='';
  document.getElementById('ipaInput').value='';
}

function updateHUD(){
  document.getElementById('hudScore').textContent=state.score;
  document.getElementById('hudLevel').textContent=state.level;
  document.getElementById('hudWave').textContent=state.wave;
  document.getElementById('hudCombo').textContent=state.combo;
  document.getElementById('hudComboBox').style.display = state.combo>1?'':'none';
  const sh = document.getElementById('shields');
  sh.innerHTML='';
  for(let i=0;i<3;i++){
    const s=document.createElement('span'); s.className='shield'+(i>=state.shields?' dead':''); sh.appendChild(s);
  }
}

// ==================== INPUT ====================
const ipaInput = document.getElementById('ipaInput');
ipaInput.addEventListener('input', e=>{
  if(!state.running) return;
  const v = e.target.value;
  const tgt = state.words[state.targetIdx];
  if(!tgt){ state.input=v; return; }
  // count keystrokes when typing a new char
  if(v.length>state.input.length){
    state.keysTotal++;
    const nc = v[v.length-1];
    const expect = tgt.ipa[v.length-1];
    if(nc===expect) state.keysCorrect++;
    else { state.combo=0; updateHUD(); }
  }
  state.input=v;
  if(v===tgt.ipa) destroyTarget();
});
ipaInput.addEventListener('keydown', e=>{
  if(!state.running) return;
  if(e.key==='Tab'){ e.preventDefault(); cycleTarget(); }
  else if(e.key==='Enter'){
    e.preventDefault();
    const tgt = state.words[state.targetIdx];
    if(tgt && state.input===tgt.ipa) destroyTarget();
    else { state.combo=0; updateHUD(); }
  }
  else if(e.key==='Escape'){ endGame(true); showView('menu'); }
});

document.getElementById('hintBtn').addEventListener('click', ()=>{
  const tgt = state.words[state.targetIdx];
  if(!tgt) return;
  state.score = Math.max(0, state.score-50);
  state.hintWord = tgt;
  state.hintTimer = 120;
  updateHUD();
  ipaInput.focus();
});

function destroyTarget(){
  const t = state.words[state.targetIdx];
  if(!t) return;
  t.dead=true;
  state.wordsTyped++;
  state.combo++;
  state.comboMax = Math.max(state.comboMax, state.combo);
  const pts = 100*t.level + state.combo*10;
  state.score += pts;
  state.explosions.push({x:t.x,y:t.y,t:0,pts});
  state.shake=8;
  // wave / level progression
  if(state.wordsTyped % 8 === 0){
    state.wave++;
    if(state.level<5 && state.wave%2===0) state.level++;
    state.spawnInterval = Math.max(900, state.spawnInterval-150);
    state.fallSpeed += 0.08;
  }
  selectTarget();
  updateHUD();
}

// ==================== LOOP ====================
function loop(ts){
  if(!state.running) return;
  const ctx = document.getElementById('gameCanvas').getContext('2d');
  ctx.save();
  if(state.shake>0){
    ctx.translate((Math.random()-.5)*state.shake,(Math.random()-.5)*state.shake);
    state.shake*=0.85; if(state.shake<.3) state.shake=0;
  }
  // bg
  ctx.fillStyle='#03040c'; ctx.fillRect(0,0,800,500);
  // stars
  ctx.fillStyle='#fff';
  state.stars.forEach(s=>{
    s.y+=s.v; if(s.y>500){s.y=0;s.x=Math.random()*800;}
    ctx.globalAlpha=Math.min(1,s.s/1.5);
    ctx.fillRect(s.x,s.y,s.s,s.s);
  });
  ctx.globalAlpha=1;

  // spawn
  if(ts - state.lastSpawn > state.spawnInterval){
    spawnWord();
    state.lastSpawn = ts;
  }

  // words
  state.words.forEach((w,i)=>{
    if(w.dead) return;
    w.y += state.fallSpeed;
    drawWord(ctx,w,i===state.targetIdx);
    if(w.y>460){
      // crash
      w.dead=true;
      state.shields--; state.combo=0; state.shake=18;
      state.explosions.push({x:w.x,y:460,t:0,pts:'-1 SHIELD',bad:true});
      updateHUD();
      if(state.shields<=0){ endGame(); }
      else if(i===state.targetIdx) selectTarget();
    }
  });
  // prune dead words to keep array clean
  state.words = state.words.filter(w=>!w.dead);

  // explosions
  state.explosions.forEach(e=>{
    e.t++;
    const r = e.t*3;
    ctx.strokeStyle = e.bad?'#ff4d6d':'#22d3ee';
    ctx.lineWidth=3; ctx.globalAlpha=Math.max(0,1-e.t/30);
    ctx.beginPath(); ctx.arc(e.x,e.y,r,0,Math.PI*2); ctx.stroke();
    ctx.fillStyle=e.bad?'#ff4d6d':'#ffd166';
    ctx.font='bold 16px Orbitron';
    ctx.fillText('+'+(e.pts||''), e.x-20, e.y - r);
    ctx.globalAlpha=1;
  });
  state.explosions = state.explosions.filter(e=>e.t<30);

  // ship
  drawShip(ctx);

  // hint overlay
  if(state.hintTimer>0 && state.hintWord){
    state.hintTimer--;
    ctx.fillStyle='rgba(20,24,70,.9)';
    ctx.fillRect(100,200,600,100);
    ctx.strokeStyle='#ffd166'; ctx.strokeRect(100,200,600,100);
    ctx.fillStyle='#ffd166'; ctx.font='bold 28px Orbitron';
    ctx.fillText('HINT: '+state.hintWord.hint, 130, 260);
    ctx.fillStyle='#22d3ee'; ctx.font='20px Fira Code,monospace';
    ctx.fillText(state.hintWord.ipa, 130, 290);
  }
  ctx.restore();
  requestAnimationFrame(loop);
}

function drawWord(ctx,w,isTarget){
  ctx.font='bold 22px Inter';
  const tw = Math.max(ctx.measureText(w.word).width, ctx.measureText(w.ipa).width)+24;
  const x = Math.max(10, Math.min(800-tw-10, w.x-tw/2));
  // box
  ctx.fillStyle = isTarget?'rgba(124,92,255,.35)':'rgba(20,24,70,.6)';
  ctx.strokeStyle = isTarget?'#22d3ee':'#3a3f7b';
  ctx.lineWidth = isTarget?2.5:1.5;
  roundRect(ctx,x,w.y-26,tw,52,10); ctx.fill(); ctx.stroke();
  // english
  ctx.fillStyle='#e9ecff';
  ctx.font='600 18px Inter';
  ctx.fillText(w.word, x+12, w.y-6);
  // ipa per-char
  ctx.font='bold 20px Fira Code,monospace';
  let cx = x+12;
  for(let i=0;i<w.ipa.length;i++){
    const ch = w.ipa[i];
    if(isTarget && i<state.input.length){
      ctx.fillStyle = state.input[i]===ch ? '#3ddc97' : '#ff4d6d';
    } else {
      ctx.fillStyle = '#cbd5ff';
    }
    ctx.fillText(ch, cx, w.y+18);
    cx += ctx.measureText(ch).width+1;
  }
}

function roundRect(ctx,x,y,w,h,r){
  ctx.beginPath();
  ctx.moveTo(x+r,y);
  ctx.arcTo(x+w,y,x+w,y+h,r);
  ctx.arcTo(x+w,y+h,x,y+h,r);
  ctx.arcTo(x,y+h,x,y,r);
  ctx.arcTo(x,y,x+w,y,r);
  ctx.closePath();
}

function drawShip(ctx){
  const x=400,y=475;
  ctx.save();
  ctx.translate(x,y);
  // glow
  const g = ctx.createRadialGradient(0,0,4,0,0,40);
  g.addColorStop(0,'rgba(124,92,255,.6)'); g.addColorStop(1,'rgba(124,92,255,0)');
  ctx.fillStyle=g; ctx.fillRect(-40,-40,80,80);
  // body
  ctx.fillStyle='#22d3ee';
  ctx.beginPath(); ctx.moveTo(0,-22); ctx.lineTo(20,16); ctx.lineTo(-20,16); ctx.closePath(); ctx.fill();
  ctx.fillStyle='#7c5cff';
  ctx.beginPath(); ctx.moveTo(0,-10); ctx.lineTo(10,12); ctx.lineTo(-10,12); ctx.closePath(); ctx.fill();
  // thruster
  ctx.fillStyle = '#ffd166';
  ctx.beginPath(); ctx.moveTo(-6,16); ctx.lineTo(0,16+10+Math.random()*8); ctx.lineTo(6,16); ctx.closePath(); ctx.fill();
  ctx.restore();
}

// ==================== END GAME ====================
async function endGame(silent){
  if(!state.running) return;
  state.running=false;
  const acc = state.keysTotal? state.keysCorrect/state.keysTotal : 0;
  const payload = {score:state.score, level_reached:state.level, words_typed:state.wordsTyped,
    accuracy:acc, combo_max:state.comboMax};
  let result = null;
  if(state.sessionId){
    try {
      const r = await fetch('/api/session/'+state.sessionId+'/score',{
        method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)
      });
      result = await r.json();
    } catch(err) {
      console.error('Failed to submit score:', err);
    }
  }
  if(silent) return;
  document.getElementById('goScore').textContent=state.score;
  document.getElementById('goLevel').textContent=state.level;
  document.getElementById('goWords').textContent=state.wordsTyped;
  document.getElementById('goAcc').textContent=Math.round(acc*100)+'%';
  document.getElementById('goCombo').textContent=state.comboMax;
  document.getElementById('goRank').innerHTML =
    result && result.entered_leaderboard ?
      `<span class="text-warning">🏆 RANK #${result.rank} ON THE LEADERBOARD!</span>` :
      `<span class="text-muted">Not ranked — try again, pilot.</span>`;
  new bootstrap.Modal(document.getElementById('gameOverModal')).show();
}

// ==================== LEADERBOARD ====================
let lbSort = {key:'score', dir:-1};
async function loadLeaderboard(){
  const r = await fetch('/api/leaderboard');
  const d = await r.json();
  renderLB(d.entries);
}
function renderLB(entries){
  entries.sort((a,b)=>(a[lbSort.key]-b[lbSort.key])*lbSort.dir);
  const body=document.getElementById('lbBody'); body.innerHTML='';
  document.getElementById('lbCount').textContent = entries.length+' pilots ranked';
  entries.forEach((e,i)=>{
    const tr=document.createElement('tr');
    if(e.player_name===state.playerName && e.score===state.score) tr.className='me';
    tr.title=`Score ${e.score} · Lvl ${e.level_reached} · Combo ${e.combo_max} · Acc ${Math.round(e.accuracy*100)}%`;
    tr.innerHTML=`<td>${i+1}</td><td><b>${escapeHtml(e.player_name)}</b></td>
      <td class="text-warning">${e.score}</td><td>${e.level_reached}</td>
      <td>${e.combo_max}</td><td>${Math.round(e.accuracy*100)}%</td><td>${e.date}</td>`;
    body.appendChild(tr);
  });
}
function escapeHtml(s){return (s||'').replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));}
document.querySelectorAll('table.lb th[data-sort]').forEach(th=>{
  th.addEventListener('click',()=>{
    const k=th.dataset.sort;
    if(lbSort.key===k) lbSort.dir*=-1; else { lbSort.key=k; lbSort.dir=-1;}
    document.querySelectorAll('th[data-sort]').forEach(t=>{
      t.textContent = t.textContent.replace(/[▼▲]/g,'').trim();
      if(t.dataset.sort===k) t.textContent += ' '+(lbSort.dir<0?'▼':'▲');
    });
    loadLeaderboard();
  });
});

showView('menu');
</script>
</body>
</html>
"""

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)