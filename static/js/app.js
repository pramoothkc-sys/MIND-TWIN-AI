let userName = "Rakshu";
let userAge = 24;
let userAgeGroup = "adult"; // "youth", "adult", "senior"
let userEmail = "rakshu@mindtwin.ai";
let selectedMood = "Good";
let selectedMoodColor = "#6C5CE0";
let ttsMuted = false;

// ============ SPEECH-TO-TEXT (STT) & TEXT-TO-SPEECH (TTS) SETUP ============
let recognition = null;
let isRecording = false;

if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  recognition = new SpeechRecognition();
  recognition.continuous = false;
  recognition.interimResults = false;
  recognition.lang = 'en-US';

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    const chatInput = document.getElementById('chatInput');
    if (chatInput) {
      chatInput.value = transcript;
      sendChatMessage();
    }
    showToast(`Voice captured: "${transcript}" 🎙️`);
  };

  recognition.onerror = (event) => {
    console.error("Speech recognition error:", event.error);
    stopRecording();
    showToast("Voice recognition error or quiet mic.");
  };

  recognition.onend = () => {
    stopRecording();
  };
}

function toggleVoiceRecord() {
  if (!recognition) {
    showToast("Speech Recognition is not supported by your browser.");
    return;
  }
  if (isRecording) {
    stopRecording();
  } else {
    startRecording();
  }
}

function startRecording() {
  if (!recognition) return;
  try {
    recognition.start();
    isRecording = true;
    const btn = document.getElementById('voiceMicBtn');
    if (btn) btn.classList.add('recording');
    showToast("Listening... Speak now! 🎙️");
  } catch (err) {
    console.error(err);
  }
}

function stopRecording() {
  if (recognition && isRecording) {
    recognition.stop();
  }
  isRecording = false;
  const btn = document.getElementById('voiceMicBtn');
  if (btn) btn.classList.remove('recording');
}

function speakText(text) {
  if (ttsMuted || !('speechSynthesis' in window)) return;
  window.speechSynthesis.cancel(); // Stop ongoing speech
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.rate = userAgeGroup === 'senior' ? 0.85 : 0.95;
  utterance.pitch = 1.05;
  window.speechSynthesis.speak(utterance);
}

function toggleMuteTTS() {
  ttsMuted = !ttsMuted;
  const btn = document.getElementById('speakerBtn');
  if (btn) {
    btn.classList.toggle('muted', ttsMuted);
    btn.textContent = ttsMuted ? "🔇" : "🔊";
  }
  if (ttsMuted) window.speechSynthesis.cancel();
  showToast(ttsMuted ? "Voice speech muted" : "Voice speech enabled 🔊");
}

// ============ AGE GROUP & THEME MANAGERS ============
function applyAgeTheme(ageGroup) {
  userAgeGroup = ageGroup;
  document.body.classList.remove('theme-youth', 'theme-adult', 'theme-senior');
  document.body.classList.add(`theme-${ageGroup}`);
  
  // Update age badge tags across page
  document.querySelectorAll('.age-badge-tag').forEach(tag => {
    tag.className = `age-badge-tag ${ageGroup}`;
    if (ageGroup === 'youth') tag.textContent = '🌟 Youth Vibe (<18)';
    else if (ageGroup === 'senior') tag.textContent = '🌸 Peace & Health (>50)';
    else tag.textContent = '⚡ Productivity (18-50)';
  });

  // Update dynamic hero copy based on age group
  const heroHeading = document.getElementById('heroHeading');
  const heroSub = document.getElementById('heroSubText');
  
  if (heroHeading && heroSub) {
    if (ageGroup === 'youth') {
      heroHeading.innerHTML = `Meet your AI twin<br>for <em>study, chill & focus</em>.`;
      heroSub.textContent = `MindTwin AI helps you balance homework, sleep, and good vibes — built specially for high school and teen daily routines!`;
    } else if (ageGroup === 'senior') {
      heroHeading.innerHTML = `Your gentle AI twin<br>for <em>peace & routine</em>.`;
      heroSub.textContent = `MindTwin AI keeps track of your daily comfort, walk routines, hydration, and restful sleep with easy voice interaction.`;
    } else {
      heroHeading.innerHTML = `Meet the twin<br>who <em>knows</em><br>your mind.`;
      heroSub.textContent = `MindTwin AI listens, learns, and grows alongside you — turning quiet daily check-ins into real clarity about your mood, stress, sleep, and energy.`;
    }
  }
}

function onAgeInputChange(val) {
  const age = parseInt(val, 10);
  if (isNaN(age)) return;
  userAge = age;
  let group = "adult";
  if (age < 18) group = "youth";
  else if (age > 50) group = "senior";
  applyAgeTheme(group);
}

// ============ NAVIGATION & AUTHENTICATION ============
function goTo(screen, opts) {
  document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
  const targetScreen = document.getElementById('screen-' + screen);
  if (targetScreen) {
    targetScreen.classList.add('active');
  }
  window.scrollTo({ top: 0, behavior: 'instant' });
  
  if (screen === 'login' && opts && opts.tab) {
    setAuthTab(opts.tab);
  }
  if (screen === 'dashboard') {
    refreshDashboardName();
  }
}

function setAuthTab(tab) {
  const isLogin = tab === 'login';
  document.getElementById('tabLoginBtn').classList.toggle('active', isLogin);
  document.getElementById('tabSignupBtn').classList.toggle('active', !isLogin);
  document.getElementById('panelLogin').classList.toggle('active', isLogin);
  document.getElementById('panelSignup').classList.toggle('active', !isLogin);
}

async function handleAuth(e, kind) {
  e.preventDefault();
  const isSignup = kind === 'signup';
  const nameInput = isSignup ? document.getElementById('signupName') : document.getElementById('loginName');
  const ageInput = isSignup ? document.getElementById('signupAge') : document.getElementById('loginAge');
  const emailInput = isSignup ? document.getElementById('signupEmail') : document.getElementById('loginEmail');
  
  const name = nameInput.value.trim();
  const age = ageInput ? parseInt(ageInput.value, 10) : 25;
  const email = emailInput ? emailInput.value.trim() : "";

  if (name) userName = name.charAt(0).toUpperCase() + name.slice(1);
  if (age) onAgeInputChange(age);
  if (email) userEmail = email;

  const endpoint = isSignup ? '/api/auth/signup' : '/api/auth/login';
  try {
    const res = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: userName, age: userAge, email: userEmail })
    });
    const data = await res.json();
    if (data.success && data.user) {
      if (data.user.age_group) applyAgeTheme(data.user.age_group);
      showToast(data.message);
      speakText(`Welcome ${userName}! Your personalized ${data.user.age_group} wellness twin is ready.`);
    }
  } catch (err) {
    showToast(`Welcome, ${userName}!`);
  }

  goTo('dashboard');
  return false;
}

async function connectSocialAuth(provider) {
  const mockNames = {
    Google: "Gmail User",
    Apple: "iOS Apple User",
    Android: "Android User"
  };
  const name = mockNames[provider] || "Connected User";

  try {
    const res = await fetch('/api/auth/social', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ provider, name, age: userAge })
    });
    const data = await res.json();
    if (data.success) {
      userName = name;
      showToast(`Connected with ${provider}! ✨`);
      speakText(`Successfully authenticated with ${provider}`);
      goTo('dashboard');
    }
  } catch (err) {
    showToast(`Connected with ${provider}!`);
    goTo('dashboard');
  }
}

function refreshDashboardName() {
  const hour = new Date().getHours();
  const greetWord = hour < 12 ? 'Good morning' : (hour < 18 ? 'Good afternoon' : 'Good evening');
  const dashElem = document.getElementById('dashGreeting');
  if (dashElem) dashElem.textContent = `${greetWord}, ${userName}! 👋`;
  
  const initial = userName.charAt(0).toUpperCase();
  const profileInitial = document.getElementById('sbProfileInitial');
  const profileInitialMobile = document.getElementById('sbProfileInitialMobile');
  if (profileInitial) profileInitial.textContent = initial;
  if (profileInitialMobile) profileInitialMobile.textContent = initial;
}

// ============ INBUILT AI CHATBOT & ROUTINE DATA STORAGE ============
async function sendChatMessage() {
  const input = document.getElementById('chatInput');
  if (!input) return;
  const msgText = input.value.trim();
  if (!msgText) return;

  appendMessage(msgText, 'user');
  input.value = '';

  try {
    const res = await fetch('/api/ai/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: msgText, age_group: userAgeGroup, user_name: userName })
    });
    const data = await res.json();
    if (data.reply) {
      appendMessage(data.reply, 'ai');
      speakText(data.reply);
    }
  } catch (err) {
    const fallback = `I've noted that in your twin memory, ${userName}! How is your energy right now?`;
    appendMessage(fallback, 'ai');
    speakText(fallback);
  }
}

function appendMessage(text, sender) {
  const container = document.getElementById('chatContainer');
  if (!container) return;
  const div = document.createElement('div');
  div.className = `chat-msg ${sender}`;
  div.textContent = text;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
}

async function submitRoutineForm(e) {
  e.preventDefault();
  const morningEnergy = document.getElementById('rtEnergy').value;
  const focusHours = document.getElementById('rtFocus').value;
  const winddown = document.getElementById('rtWinddown').value;
  const sleepHours = document.getElementById('rtSleep').value;
  const stress = document.getElementById('rtStress').value;

  try {
    const res = await fetch('/api/ai/routine', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_email: userEmail,
        morning_energy: morningEnergy,
        focus_hours: focusHours,
        winddown_activity: winddown,
        sleep_hours: sleepHours,
        stress_level: stress
      })
    });
    const data = await res.json();
    if (data.success) {
      showToast("Daily routine data saved in your AI twin log! 📊");
      speakText("Your routine data has been saved successfully.");
      appendMessage(`Saved routine: Energy ${morningEnergy}, Sleep ${sleepHours}, Stress ${stress}`, 'ai');
    }
  } catch (err) {
    showToast("Routine recorded locally!");
  }
  return false;
}

// Check-in modal functions
function openCheckin() {
  const modal = document.getElementById('checkinModal');
  if (modal) modal.classList.add('active');
}

function closeCheckin() {
  const modal = document.getElementById('checkinModal');
  if (modal) modal.classList.remove('active');
}

function selectMood(btn) {
  document.querySelectorAll('.mood-opt').forEach(b => b.classList.remove('selected'));
  btn.classList.add('selected');
  selectedMood = btn.dataset.mood;
  selectedMoodColor = btn.dataset.color;
}

async function submitCheckin() {
  const snapVal = document.getElementById('snapMoodVal');
  if (snapVal) {
    snapVal.textContent = selectedMood;
    snapVal.style.color = selectedMoodColor;
  }
  document.documentElement.style.setProperty('--lavender-2', selectedMoodColor);
  closeCheckin();

  try {
    const res = await fetch('/api/checkin', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user: userName, mood: selectedMood, color: selectedMoodColor })
    });
    const data = await res.json();
    showToast(data.message || `Check-in saved — feeling ${selectedMood} today 💜`);
    speakText(`Check in saved. You are feeling ${selectedMood} today.`);
  } catch (err) {
    showToast(`Check-in saved — feeling ${selectedMood} today 💜`);
  }
}


// User Story Submission
async function submitUserStory(e) {
  e.preventDefault();
  const nameVal = document.getElementById('storyName').value.trim();
  const quoteVal = document.getElementById('storyQuote').value.trim();
  const moodVal = document.getElementById('storyMood').value;

  if (!quoteVal) return false;

  try {
    const res = await fetch('/api/stories', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: nameVal, quote: quoteVal, mood: moodVal, age_group: userAgeGroup })
    });
    const data = await res.json();

    if (data.success) {
      showToast("Thank you! Your story has been shared ✨");
      speakText("Thank you for sharing your story with the community.");
      document.getElementById('storyQuote').value = "";
      setTimeout(() => location.reload(), 1200);
    }
  } catch (err) {
    showToast("Story submitted! 💜");
  }
  return false;
}

function showToast(msg) {
  const t = document.getElementById('toast');
  if (t) {
    t.textContent = msg;
    t.classList.add('show');
    setTimeout(() => t.classList.remove('show'), 2800);
  }
}

// Rotating quotes on login screen
const quotes = [
  `"You've got this. Small steps today, better you tomorrow."`,
  `"Your twin doesn't judge — it just listens, and remembers."`,
  `"Every check-in is a small act of honesty with yourself."`
];
let qIndex = 0;
setInterval(() => {
  const qEl = document.getElementById('loginQuote');
  if (qEl) {
    qIndex = (qIndex + 1) % quotes.length;
    qEl.style.opacity = 0;
    setTimeout(() => {
      qEl.textContent = quotes[qIndex];
      qEl.style.opacity = 1;
    }, 300);
    document.querySelectorAll('#quoteDots span').forEach((d, i) => d.classList.toggle('active', i === qIndex));
  }
}, 3800);

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.sb-item[data-view]').forEach(el => {
    el.addEventListener('click', () => {
      document.querySelectorAll('.sb-item[data-view]').forEach(i => i.classList.remove('active'));
      el.classList.add('active');
      if (el.dataset.view === 'chat') {
        const chatWidget = document.getElementById('aiVoiceWidget');
        if (chatWidget) chatWidget.scrollIntoView({ behavior: 'smooth' });
        showToast('Opening voice chat with Mindy ✨');
      } else if (el.dataset.view !== 'home') {
        showToast('This section is coming soon in your twin ✨');
      }
    });
  });

  if (window.location.hash === '#stories') {
    const storiesElem = document.getElementById('stories');
    if (storiesElem) storiesElem.scrollIntoView({ behavior: 'smooth' });
  }
});
