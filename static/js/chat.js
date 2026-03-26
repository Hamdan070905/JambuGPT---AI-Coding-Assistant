/* ═══════════════════════════════════════════════════════
   JambuGPT — chat.js
   Features: markdown, code copy, animated bg, theme toggle
═══════════════════════════════════════════════════════ */

/* ── PARTICLE CANVAS BACKGROUND ──────────────────────── */
(function initCanvas() {
  const canvas = document.getElementById('bgCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  let W, H, particles;

  function resize() {
    W = canvas.width  = window.innerWidth;
    H = canvas.height = window.innerHeight;
  }

  function mkParticle() {
    return {
      x: Math.random() * W,
      y: Math.random() * H,
      r: Math.random() * 1.5 + 0.3,
      vx: (Math.random() - 0.5) * 0.3,
      vy: (Math.random() - 0.5) * 0.3,
      life: Math.random()
    };
  }

  function init() {
    resize();
    particles = Array.from({ length: 120 }, mkParticle);
  }

  function draw() {
    ctx.clearRect(0, 0, W, H);
    const isDark = document.documentElement.getAttribute('data-theme') !== 'light';

    particles.forEach(p => {
      p.x += p.vx; p.y += p.vy; p.life += 0.003;
      if (p.x < 0 || p.x > W || p.y < 0 || p.y > H) {
        Object.assign(p, mkParticle());
      }
      const alpha = 0.4 + 0.4 * Math.sin(p.life * Math.PI);
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = isDark
        ? `rgba(124,111,255,${alpha * 0.6})`
        : `rgba(91,79,216,${alpha * 0.3})`;
      ctx.fill();
    });

    // Draw connecting lines
    for (let i = 0; i < particles.length; i++) {
      for (let j = i + 1; j < particles.length; j++) {
        const dx = particles[i].x - particles[j].x;
        const dy = particles[i].y - particles[j].y;
        const dist = Math.sqrt(dx * dx + dy * dy);
        if (dist < 90) {
          ctx.beginPath();
          ctx.moveTo(particles[i].x, particles[i].y);
          ctx.lineTo(particles[j].x, particles[j].y);
          const alpha = (1 - dist / 90) * 0.15;
          ctx.strokeStyle = isDark
            ? `rgba(124,111,255,${alpha})`
            : `rgba(91,79,216,${alpha * 0.5})`;
          ctx.lineWidth = 0.5;
          ctx.stroke();
        }
      }
    }

    requestAnimationFrame(draw);
  }

  window.addEventListener('resize', resize);
  init();
  draw();
})();

/* ── ELEMENTS ─────────────────────────────────────────── */
const msgInput     = document.getElementById('msgInput');
const sendBtn      = document.getElementById('sendBtn');
const messagesList = document.getElementById('messagesList');
const typingBar    = document.getElementById('typingBar');
const welcomeScreen = document.getElementById('welcomeScreen');
const chatArea     = document.getElementById('chatArea');
const clearBtn     = document.getElementById('clearBtn');
const newChatBtn   = document.getElementById('newChatBtn');
const sidebarToggle = document.getElementById('sidebarToggle');
const sidebar      = document.getElementById('sidebar');
const main         = document.getElementById('main');
const themeToggle  = document.getElementById('themeToggle');
const toast        = document.getElementById('toast');

let isBusy = false;

/* ── MARKED CONFIG ────────────────────────────────────── */
if (window.marked) {
  marked.setOptions({
    breaks: true,
    gfm: true
  });
}

/* ── HELPERS ──────────────────────────────────────────── */
function showToast(msg = 'Copied!') {
  toast.textContent = msg;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 2000);
}

function copyText(text) {
  navigator.clipboard.writeText(text).then(() => showToast('Copied!'));
}

function formatTime(ts) {
  return new Date(ts).toLocaleTimeString([], { hour:'2-digit', minute:'2-digit' });
}

function renderMarkdown(text) {
  if (!window.marked) return text.replace(/\n/g, '<br>');
  return marked.parse(text);
}

function addCopyButtonsToPreBlocks(el) {
  el.querySelectorAll('pre').forEach(pre => {
    if (pre.querySelector('.copy-btn')) return;
    const btn = document.createElement('button');
    btn.className = 'copy-btn';
    btn.textContent = 'copy';
    btn.addEventListener('click', () => {
      const code = pre.querySelector('code');
      copyText(code ? code.innerText : pre.innerText);
      btn.textContent = 'copied!';
      setTimeout(() => btn.textContent = 'copy', 2000);
    });
    pre.style.position = 'relative';
    pre.appendChild(btn);
  });
}

function hideWelcome() {
  if (welcomeScreen && welcomeScreen.style.display !== 'none') {
    welcomeScreen.style.display = 'none';
  }
}

/* ── ADD MESSAGE TO DOM ───────────────────────────────── */
function addMessage(role, content, meta = {}) {
  hideWelcome();

  const msg = document.createElement('div');
  msg.className = `message ${role}`;

  const avatar = document.createElement('div');
  avatar.className = 'msg-avatar';
  avatar.textContent = role === 'user' ? 'U' : 'J';

  const body = document.createElement('div');
  body.className = 'msg-body';

  const bubble = document.createElement('div');
  bubble.className = 'msg-bubble';

  if (role === 'bot') {
    bubble.innerHTML = renderMarkdown(content);
    addCopyButtonsToPreBlocks(bubble);
  } else {
    // User — plain text, escape HTML
    bubble.textContent = content;
  }

  body.appendChild(bubble);

  // Meta row
  const metaRow = document.createElement('div');
  metaRow.className = 'msg-meta';

  const time = document.createElement('span');
  time.className = 'msg-time';
  time.textContent = formatTime(meta.timestamp || Date.now());
  metaRow.appendChild(time);

  if (role === 'bot') {
    // Copy entire response
    const copyBtn = document.createElement('button');
    copyBtn.className = 'copy-msg-btn';
    copyBtn.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg> copy`;
    copyBtn.addEventListener('click', () => copyText(content));
    metaRow.appendChild(copyBtn);

    if (meta.elapsed) {
      const badge = document.createElement('span');
      badge.className = 'elapsed-badge';
      badge.textContent = `${meta.elapsed}s`;
      metaRow.appendChild(badge);
    }
  }

  body.appendChild(metaRow);
  msg.appendChild(avatar);
  msg.appendChild(body);
  messagesList.appendChild(msg);

  // Scroll to bottom
  chatArea.scrollTo({ top: chatArea.scrollHeight, behavior: 'smooth' });

  return msg;
}

/* ── STREAMING-STYLE BOT RESPONSE ─────────────────────── */
function typewriterBot(content, meta = {}) {
  hideWelcome();

  const msg = document.createElement('div');
  msg.className = 'message bot';

  const avatar = document.createElement('div');
  avatar.className = 'msg-avatar';
  avatar.textContent = 'J';

  const body = document.createElement('div');
  body.className = 'msg-body';

  const bubble = document.createElement('div');
  bubble.className = 'msg-bubble';

  body.appendChild(bubble);
  msg.appendChild(avatar);
  msg.appendChild(body);
  messagesList.appendChild(msg);

  // Render markdown immediately (for code blocks etc.)
  bubble.innerHTML = renderMarkdown(content);
  addCopyButtonsToPreBlocks(bubble);

  // Meta
  const metaRow = document.createElement('div');
  metaRow.className = 'msg-meta';
  const time = document.createElement('span');
  time.className = 'msg-time';
  time.textContent = formatTime(Date.now());
  metaRow.appendChild(time);

  const copyBtn = document.createElement('button');
  copyBtn.className = 'copy-msg-btn';
  copyBtn.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg> copy`;
  copyBtn.addEventListener('click', () => copyText(content));
  metaRow.appendChild(copyBtn);

  if (meta.elapsed) {
    const badge = document.createElement('span');
    badge.className = 'elapsed-badge';
    badge.textContent = `${meta.elapsed}s`;
    metaRow.appendChild(badge);
  }

  body.appendChild(metaRow);
  chatArea.scrollTo({ top: chatArea.scrollHeight, behavior: 'smooth' });
}

/* ── SEND MESSAGE ─────────────────────────────────────── */
async function sendMessage(text) {
  const message = (text || msgInput.value).trim();
  if (!message || isBusy) return;

  isBusy = true;
  sendBtn.disabled = true;
  msgInput.value = '';
  msgInput.style.height = 'auto';

  addMessage('user', message);
  typingBar.style.display = 'flex';
  chatArea.scrollTo({ top: chatArea.scrollHeight, behavior: 'smooth' });

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message })
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.error || `HTTP ${res.status}`);
    }

    const data = await res.json();
    typingBar.style.display = 'none';
    typewriterBot(data.response, { elapsed: data.elapsed });

  } catch (err) {
    typingBar.style.display = 'none';
    typewriterBot(`⚠️ **Error:** ${err.message}\n\nMake sure your Groq API key is set correctly in \`.env\`.`);
  } finally {
    isBusy = false;
    sendBtn.disabled = msgInput.value.trim() === '';
    msgInput.focus();
  }
}

/* ── CLEAR CHAT ───────────────────────────────────────── */
async function clearChat() {
  if (!confirm('Clear this conversation?')) return;
  await fetch('/api/clear', { method: 'POST' });
  messagesList.innerHTML = '';
  if (welcomeScreen) welcomeScreen.style.display = '';
}

/* ── INPUT EVENTS ─────────────────────────────────────── */
msgInput.addEventListener('input', function () {
  this.style.height = 'auto';
  this.style.height = Math.min(this.scrollHeight, 160) + 'px';
  sendBtn.disabled = this.value.trim() === '' || isBusy;
});

msgInput.addEventListener('keydown', function (e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    if (!sendBtn.disabled) sendMessage();
  }
});

sendBtn.addEventListener('click', () => sendMessage());
clearBtn.addEventListener('click', clearChat);
newChatBtn.addEventListener('click', clearChat);

/* ── PROMPT CHIPS ─────────────────────────────────────── */
document.querySelectorAll('.prompt-chip').forEach(chip => {
  chip.addEventListener('click', () => {
    const prompt = chip.getAttribute('data-prompt');
    sendMessage(prompt);
  });
});

/* ── SIDEBAR TOGGLE ───────────────────────────────────── */
sidebarToggle.addEventListener('click', () => {
  sidebar.classList.toggle('collapsed');
  main.classList.toggle('expanded');
});

/* ── THEME TOGGLE ─────────────────────────────────────── */
themeToggle.addEventListener('click', () => {
  const isLight = document.documentElement.getAttribute('data-theme') === 'light';
  document.documentElement.setAttribute('data-theme', isLight ? 'dark' : 'light');
  themeToggle.querySelector('span').textContent = isLight ? 'Light mode' : 'Dark mode';
});

/* ── FOCUS INPUT ON LOAD ──────────────────────────────── */
window.addEventListener('DOMContentLoaded', () => msgInput.focus());
