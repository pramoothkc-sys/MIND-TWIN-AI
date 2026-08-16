"""
MindTwin AI — Standalone Python Flask Server & Website with STT, TTS, & Age Themes
----------------------------------------------------------------------------------
Run using:
    py standalone_app.py

Open browser at:
    http://127.0.0.1:5000
"""

from flask import Flask, jsonify, request, render_template_string
import datetime

app = Flask(__name__)

STORIES = [
    {
        "id": 1,
        "name": "Anaya R.",
        "role": "Teen user (16), 4 months",
        "quote": "I stopped dreading study stress — Mindy gives me quick 2-minute break reminders between homework!",
        "avatar_gradient": "linear-gradient(135deg, #FFB27A, #F2789A)",
        "mood": "Calm",
        "days_streak": 120
    },
    {
        "id": 2,
        "name": "Devraj K.",
        "role": "Working Professional (34), 9 months",
        "quote": "Seeing sleep and work stress on the same chart made a pattern obvious I'd missed for a year.",
        "avatar_gradient": "linear-gradient(135deg, #5FCB9B, #8C7EE8)",
        "mood": "Reflective",
        "days_streak": 270
    },
    {
        "id": 3,
        "name": "Sofia L.",
        "role": "Senior Community Member (62), 2 months",
        "quote": "The high-contrast view and voice features make morning routine tracking so soothing and simple.",
        "avatar_gradient": "linear-gradient(135deg, #F2789A, #FFB27A)",
        "mood": "Grateful",
        "days_streak": 60
    }
]

ROUTINES = []
CHECKINS = []

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>MindTwin AI — Voice & Age-Tailored Python Application</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,600;0,9..144,700;1,9..144,500&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {
    --ink: #1C1533; --dusk: #2E2456; --lavender: #8C7EE8; --lavender-2: #6C5CE0;
    --mist: #EDEAFB; --cream: #FBF9FF; --peach: #FFB27A; --mint: #5FCB9B; --rose: #F2789A;
    --line: rgba(28,21,51,0.09); --shadow-card: 0 2px 16px rgba(28,21,51,0.06); --radius: 22px;
  }
  *{box-sizing:border-box;} html,body{margin:0;padding:0;scroll-behavior:smooth;}
  body{ font-family:'Inter',sans-serif; background:var(--cream); color:var(--ink); -webkit-font-smoothing:antialiased; }
  h1,h2,h3{ font-family:'Fraunces', serif; letter-spacing:-0.01em; }
  a{color:inherit;text-decoration:none;} button{font-family:inherit;cursor:pointer;border:none;background:none;}
  .screen{ display:none; min-height:100vh; } .screen.active{ display:block; animation:fadeIn .5s cubic-bezier(.22,.9,.32,1); }
  @keyframes fadeIn{ from{opacity:0; transform:translateY(6px);} to{opacity:1; transform:translateY(0);} }

  /* THEMES */
  body.theme-youth{ --lavender-2: #FF5E7E; --lavender: #FF8BA7; --mist: #FFF0F5; }
  body.theme-senior{ --ink: #0F0A1E; --cream: #FAF9F5; --mist: #EAE6DF; --lavender-2: #4A3BB5; font-size:17px; }

  .twin-orb{ position:relative; width:var(--orb-size, 220px); height:var(--orb-size, 220px); filter: url(#goo); }
  .twin-orb .blob{ position:absolute; border-radius:50%; animation: float 9s infinite; }
  .twin-orb .blob-you{ width:62%; height:62%; top:8%; left:4%; background: radial-gradient(circle at 35% 30%, #C7BEF2, var(--lavender-2) 70%); }
  .twin-orb .blob-twin{ width:56%; height:56%; bottom:6%; right:2%; background: radial-gradient(circle at 60% 35%, #fff, var(--peach) 65%, var(--rose) 100%); }
  @keyframes float{ 0%,100%{ transform:translate(0,0) scale(1); } 50%{ transform:translate(6%, -6%) scale(1.04); } }
  .orb-wrap{ display:flex; align-items:center; justify-content:center; }

  .nav{ position:sticky; top:0; z-index:50; display:flex; align-items:center; justify-content:space-between; padding:20px 5vw; background:rgba(251,249,255,0.86); backdrop-filter:blur(14px); border-bottom:1px solid var(--line); }
  .brand{ display:flex; align-items:center; gap:10px; cursor:pointer; }
  .brand-mark{ width:38px;height:38px;border-radius:50%; background: linear-gradient(135deg, var(--lavender), var(--peach)); }
  .brand-name{ font-family:'Fraunces', serif; font-weight:600; font-size:19px; }
  .brand-name span{ display:block; font-family:'Inter'; font-weight:500; font-size:11px; color:#6b6285; text-transform:uppercase; }
  .btn{ display:inline-flex; align-items:center; justify-content:center; gap:8px; padding:12px 24px; border-radius:100px; font-weight:600; font-size:14.5px; }
  .btn-primary{ background: linear-gradient(135deg, var(--lavender-2), var(--lavender)); color:#fff; }
  .btn-ghost{ background:var(--mist); color:var(--ink); } .btn-outline{ border:1.5px solid var(--line); color:var(--ink); } .btn-sm{ padding:9px 18px; font-size:13px; }

  .hero{ display:grid; grid-template-columns:1.05fr 0.95fr; gap:40px; align-items:center; padding:70px 5vw 40px; max-width:1280px; margin:0 auto; }
  .eyebrow{ display:inline-flex; align-items:center; gap:8px; font-size:12.5px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:var(--lavender-2); background:var(--mist); padding:7px 14px; border-radius:100px; margin-bottom:22px; }
  .hero h1{ font-size:clamp(38px,5vw,58px); line-height:1.04; font-weight:600; margin:0 0 22px; }
  .hero h1 em{ font-style:italic; font-weight:500; color:var(--lavender-2); }
  .hero p.lead{ font-size:18px; line-height:1.6; color:#4a4266; max-width:480px; margin:0 0 32px; }
  
  /* SOCIAL LOGIN GRID */
  .social-grid{ display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin:16px 0; }
  .social-btn{ display:flex; flex-direction:column; align-items:center; gap:4px; padding:10px; border:1.5px solid var(--line); border-radius:14px; font-size:12px; font-weight:600; background:#fff; cursor:pointer; }
  .social-btn:hover{ border-color:var(--lavender); background:var(--mist); }

  /* VOICE ASSISTANT WIDGET */
  .ai-voice-widget{ background:#fff; border-radius:24px; padding:24px; box-shadow:var(--shadow-card); margin-bottom:24px; }
  .chat-box{ background:var(--mist); border-radius:18px; padding:18px; max-height:220px; overflow-y:auto; display:flex; flex-direction:column; gap:10px; margin-bottom:14px; }
  .chat-msg{ max-width:80%; padding:10px 14px; border-radius:14px; font-size:14px; }
  .chat-msg.ai{ background:#fff; align-self:flex-start; } .chat-msg.user{ background:var(--lavender-2); color:#fff; align-self:flex-end; }
  .chat-input-row{ display:flex; gap:10px; } .chat-input-row input{ flex:1; padding:12px 18px; border-radius:100px; border:1.5px solid var(--line); }
  .voice-btn{ width:44px; height:44px; border-radius:50%; background:var(--lavender-2); color:#fff; display:flex; align-items:center; justify-content:center; font-size:18px; }
  .voice-btn.recording{ background:var(--rose); animation:pulse 1s infinite; }
  @keyframes pulse{ 0%,100%{transform:scale(1);} 50%{transform:scale(1.1);} }

  section{ padding:90px 5vw; max-width:1280px; margin:0 auto; }
  .section-head{ max-width:620px; margin:0 auto 56px; text-align:center; }
  .testi-strip{ display:grid; grid-template-columns:repeat(3,1fr); gap:20px; }
  .testi-card{ background:var(--mist); border-radius:var(--radius); padding:28px; position:relative; }
  .testi-card p{ font-size:15px; line-height:1.6; color:#3a3358; margin:0 0 18px; }
  .testi-who{ display:flex; align-items:center; gap:10px; }
  .testi-who .tw-ava{ width:36px;height:36px;border-radius:50%; background:linear-gradient(135deg,var(--lavender),var(--peach)); display:flex;align-items:center;justify-content:center; color:#fff; font-weight:700; }

  footer{ border-top:1px solid var(--line); padding:40px 5vw; display:flex; justify-content:space-between; max-width:1280px; margin:0 auto; }
  .toast{ position:fixed; bottom:30px; left:50%; transform:translateX(-50%) translateY(20px); background:var(--ink); color:#fff; padding:14px 24px; border-radius:100px; opacity:0; transition:.35s; z-index:300; }
  .toast.show{ opacity:1; transform:translateX(-50%) translateY(0); }
  @media(max-width:900px){ .hero,.testi-strip,.social-grid{ grid-template-columns:1fr; } }
</style>
</head>
<body class="theme-adult">

<svg width="0" height="0">
  <filter id="goo">
    <feGaussianBlur in="SourceGraphic" stdDeviation="8" result="blur" />
    <feColorMatrix in="blur" mode="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 22 -10" result="goo" />
  </filter>
</svg>

<div class="screen active" id="screen-landing">
  <nav class="nav">
    <div class="brand" onclick="window.scrollTo(0,0)">
      <div class="brand-mark"></div>
      <div class="brand-name">MindTwin AI<span>Python STT & TTS</span></div>
    </div>
    <div class="nav-links">
      <a href="#features">Features</a>
      <a href="#stories">Stories</a>
    </div>
    <div>
      <button class="btn btn-primary btn-sm" onclick="showToast('STT & TTS Active 🎙️')">Voice Ready 🎙️</button>
    </div>
  </nav>

  <section class="hero">
    <div>
      <div class="eyebrow">Age-Tailored Landing & Voice Assistant</div>
      <h1 id="heroHeading">Meet the twin<br>who <em>knows</em><br>your mind.</h1>
      <p class="lead" id="heroSubText">MindTwin AI listens, learns, and grows alongside you — turning quiet daily check-ins into real clarity.</p>

      <div style="margin-bottom:20px; display:flex; gap:8px;">
        <button class="btn btn-ghost btn-sm" onclick="setAgeTheme('youth')">🌟 Youth (<18)</button>
        <button class="btn btn-ghost btn-sm" onclick="setAgeTheme('adult')">⚡ Adults (18-50)</button>
        <button class="btn btn-ghost btn-sm" onclick="setAgeTheme('senior')">🌸 Seniors (>50)</button>
      </div>

      <div class="social-grid">
        <button class="social-btn" onclick="showToast('Gmail Google Auth Connected!')"><span>🔵</span>Gmail</button>
        <button class="social-btn" onclick="showToast('Apple iOS Auth Connected!')"><span>🍎</span>Apple (iOS)</button>
        <button class="social-btn" onclick="showToast('Android Auth Connected!')"><span>🤖</span>Android</button>
      </div>
    </div>
    <div class="hero-visual">
      <div class="orb-wrap">
        <div class="twin-orb" style="--orb-size:260px;">
          <div class="blob blob-you"></div>
          <div class="blob blob-twin"></div>
        </div>
      </div>
    </div>
  </section>

  <!-- VOICE AI CHAT WIDGET -->
  <section>
    <div class="ai-voice-widget">
      <h3>🎙️ Mindy Voice AI Assistant (Speech-to-Text & Text-to-Speech)</h3>
      <div class="chat-box" id="chatBox">
        <div class="chat-msg ai">Hello! I am Mindy. Speak using your microphone or type a question about your daily routine! 🌟</div>
      </div>
      <div class="chat-input-row">
        <button class="voice-btn" id="micBtn" onclick="toggleMic()">🎙️</button>
        <input type="text" id="chatIn" placeholder="Talk or ask about your routine..." onkeypress="if(event.key==='Enter') sendChat()" />
        <button class="btn btn-primary btn-sm" onclick="sendChat()">Send ✨</button>
      </div>
    </div>
  </section>

  <section id="stories">
    <div class="section-head">
      <div class="eyebrow">Real check-ins</div>
      <h2>Small steps, told honestly</h2>
    </div>

    <div class="testi-strip">
      {% for story in stories %}
      <div class="testi-card">
        <p>"{{ story.quote }}"</p>
        <div class="testi-who">
          <div class="tw-ava" style="background: {{ story.avatar_gradient }};">{{ story.name[0] }}</div>
          <div><b>{{ story.name }}</b><span>{{ story.role }}</span></div>
        </div>
      </div>
      {% endfor %}
    </div>
  </section>

  <footer>
    <div><b>MindTwin AI</b> — STT/TTS & Age Personalization</div>
    <div>© 2026 MindTwin AI</div>
  </footer>
</div>

<div class="toast" id="toast"></div>

<script>
let ttsMuted = false;
let isRec = false;
let rec = null;

if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  rec = new SR();
  rec.onresult = (e) => {
    document.getElementById('chatIn').value = e.results[0][0].transcript;
    sendChat();
  };
  rec.onend = () => { isRec = false; document.getElementById('micBtn').classList.remove('recording'); };
}

function toggleMic() {
  if (!rec) { showToast('STT not supported in browser'); return; }
  if (isRec) { rec.stop(); isRec = false; document.getElementById('micBtn').classList.remove('recording'); }
  else { rec.start(); isRec = true; document.getElementById('micBtn').classList.add('recording'); showToast('Listening... 🎙️'); }
}

function speak(text) {
  if (ttsMuted || !('speechSynthesis' in window)) return;
  window.speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  window.speechSynthesis.speak(u);
}

function setAgeTheme(group) {
  document.body.className = `theme-${group}`;
  showToast(`Applied ${group.toUpperCase()} theme!`);
}

function showToast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg; t.classList.add('show');
  setTimeout(()=>t.classList.remove('show'),2800);
}

async function sendChat() {
  const inp = document.getElementById('chatIn');
  const txt = inp.value.trim();
  if(!txt) return;

  const box = document.getElementById('chatBox');
  box.innerHTML += `<div class="chat-msg user">${txt}</div>`;
  inp.value = '';

  const res = await fetch('/api/ai/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({ message: txt })
  });
  const data = await res.json();
  const reply = data.reply || "I've noted that in your twin routine log!";
  box.innerHTML += `<div class="chat-msg ai">${reply}</div>`;
  box.scrollTop = box.scrollHeight;
  speak(reply);
}
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_TEMPLATE, stories=STORIES)

@app.route("/api/ai/chat", methods=["POST"])
def api_ai_chat():
    data = request.get_json() or {}
    msg = data.get("message", "").lower()
    if "routine" in msg:
        reply = "Let's log your daily routine! What time did you wake up today and how is your energy (1-10)?"
    elif "sleep" in msg or "tired" in msg:
        reply = "Getting 7.5 hours of sleep optimizes your mental clarity tomorrow!"
    else:
        reply = f"I have saved that insight in your daily twin wellness log."
    return jsonify({"success": True, "reply": reply})

if __name__ == "__main__":
    print("\n" + "="*60)
    print(" MindTwin AI Python Server Running (STT/TTS & Age Themes)!")
    print(" URL: http://127.0.0.1:5000")
    print("="*60 + "\n")
    app.run(debug=True, port=5000)
