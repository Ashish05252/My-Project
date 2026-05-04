/**
 * app.js — TruthLens Frontend Logic
 * Handles: theme toggle, live counters, fetch /predict, result rendering, history
 */

'use strict';

// ─── DOM References ───────────────────────────────────────────────────────────
const themeToggle    = document.getElementById('themeToggle');
const themeIcon      = themeToggle.querySelector('.theme-icon');
const newsInput      = document.getElementById('newsInput');
const charCount      = document.getElementById('charCount');
const wordCount      = document.getElementById('wordCount');
const checkBtn       = document.getElementById('checkBtn');
const sampleBtn      = document.getElementById('sampleBtn');
const clearBtn       = document.getElementById('clearBtn');
const inputError     = document.getElementById('inputError');
const resultSection  = document.getElementById('resultSection');
const historySection = document.getElementById('historySection');
const historyList    = document.getElementById('historyList');
const clearHistoryBtn= document.getElementById('clearHistoryBtn');

// Result elements
const resultBadge       = document.getElementById('resultBadge');
const resultIcon        = document.getElementById('resultIcon');
const resultLabel       = document.getElementById('resultLabel');
const resultDesc        = document.getElementById('resultDesc');
const resultWords       = document.getElementById('resultWords');
const resultTime        = document.getElementById('resultTime');
const realBar           = document.getElementById('realBar');
const fakeBar           = document.getElementById('fakeBar');
const realPct           = document.getElementById('realPct');
const fakePct           = document.getElementById('fakePct');
const confidenceBar     = document.getElementById('confidenceBar');
const confidenceValue   = document.getElementById('confidenceValue');
const confidenceTrack   = document.querySelector('.confidence-track');

// ─── Sample news texts ────────────────────────────────────────────────────────
const SAMPLES = [
  {
    type: 'real',
    text: `Scientists at NASA have confirmed the presence of water ice near the lunar south pole using data from the Lunar Reconnaissance Orbiter. The findings, published in the journal Nature Geoscience, suggest that water ice exists in permanently shadowed regions of the Moon. Researchers believe these deposits could support future crewed missions by providing a source of drinking water and hydrogen fuel. The discovery represents a significant milestone in the agency's Artemis program, which aims to establish a sustainable human presence on the Moon by the end of the decade.`
  },
  {
    type: 'fake',
    text: `BREAKING EXCLUSIVE: Government scientists ADMIT 5G towers secretly installed microchips in COVID-19 vaccines that track your every movement via smartphone signals! Whistleblower doctors are being SILENCED for revealing the truth. Mainstream media refuses to report this because they are PAID by Big Pharma! Share this before it gets deleted! Sources inside the Pentagon confirm the deep state has been planning this population control scheme since 2001. Wake up sheeple — they want to control your mind through the towers built near schools and hospitals!`
  },
  {
    type: 'real',
    text: `The Federal Reserve announced on Wednesday that it is holding its benchmark interest rate steady in the range of 5.25% to 5.5%, in line with analyst expectations. Fed Chair Jerome Powell said at a press conference that while inflation has shown signs of easing, officials want to see more consistent data before considering rate cuts. The central bank's next policy meeting is scheduled for July, and markets are currently pricing in a roughly 60% chance of at least one rate reduction before the end of the year, according to CME FedWatch data.`
  }
];

let sampleIndex = 0;

// ─── History (localStorage) ───────────────────────────────────────────────────
const HISTORY_KEY = 'truthlens_history';
let history = [];

function loadHistory() {
  try {
    history = JSON.parse(localStorage.getItem(HISTORY_KEY)) || [];
  } catch {
    history = [];
  }
  renderHistory();
}

function saveHistory() {
  localStorage.setItem(HISTORY_KEY, JSON.stringify(history.slice(0, 20)));
}

function addToHistory(entry) {
  history.unshift(entry);
  if (history.length > 20) history.pop();
  saveHistory();
  renderHistory();
}

function renderHistory() {
  if (history.length === 0) {
    historySection.hidden = true;
    return;
  }
  historySection.hidden = false;
  historyList.innerHTML = '';

  history.forEach((item, idx) => {
    const li = document.createElement('li');
    li.className = 'history-item';
    li.setAttribute('role', 'listitem');
    li.setAttribute('tabindex', '0');
    li.setAttribute('aria-label', `${item.prediction} — ${item.snippet}`);

    const cls = item.prediction === 'REAL' ? 'real' : 'fake';

    li.innerHTML = `
      <div class="history-dot ${cls}"></div>
      <div class="history-text">
        <div class="history-snippet">${escapeHtml(item.snippet)}</div>
        <div class="history-meta">${item.words} words · ${item.confidence}% confidence · ${item.time}</div>
      </div>
      <div class="history-verdict ${cls}">${item.prediction}</div>
    `;

    // Click to restore text
    li.addEventListener('click', () => {
      newsInput.value = item.fullText;
      updateCounters();
      newsInput.focus();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    li.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') li.click();
    });

    historyList.appendChild(li);
  });
}

// ─── Theme Toggle ─────────────────────────────────────────────────────────────
function applyTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  themeIcon.textContent = theme === 'dark' ? '🌙' : '☀️';
  localStorage.setItem('truthlens_theme', theme);
}

function initTheme() {
  const saved = localStorage.getItem('truthlens_theme');
  const preferred = window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  applyTheme(saved || preferred);
}

themeToggle.addEventListener('click', () => {
  const current = document.documentElement.getAttribute('data-theme');
  applyTheme(current === 'dark' ? 'light' : 'dark');
});

// ─── Live Counters ────────────────────────────────────────────────────────────
function updateCounters() {
  const text = newsInput.value;
  const chars = text.length;
  const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;

  charCount.textContent = `${chars.toLocaleString()} / 20,000 chars`;
  wordCount.textContent = `${words.toLocaleString()} word${words !== 1 ? 's' : ''}`;

  charCount.style.color = chars > 18000 ? 'var(--fake-color)' : '';
}

newsInput.addEventListener('input', updateCounters);

// ─── Buttons ──────────────────────────────────────────────────────────────────
sampleBtn.addEventListener('click', () => {
  const sample = SAMPLES[sampleIndex % SAMPLES.length];
  sampleIndex++;
  newsInput.value = sample.text;
  updateCounters();
  newsInput.focus();
  hideError();
});

clearBtn.addEventListener('click', () => {
  newsInput.value = '';
  updateCounters();
  hideError();
  resultSection.hidden = true;
  newsInput.focus();
});

clearHistoryBtn.addEventListener('click', () => {
  history = [];
  saveHistory();
  renderHistory();
});

// ─── Error Helpers ────────────────────────────────────────────────────────────
function showError(msg) {
  inputError.textContent = msg;
  inputError.hidden = false;
  inputError.style.animation = 'none';
  requestAnimationFrame(() => { inputError.style.animation = ''; });
}

function hideError() {
  inputError.hidden = true;
}

// ─── Check News ───────────────────────────────────────────────────────────────
function setLoading(loading) {
  if (loading) {
    checkBtn.disabled = true;
    checkBtn.classList.add('loading');
    checkBtn.querySelector('.btn-spinner').hidden = false;
    checkBtn.querySelector('.btn-text').textContent = 'Analysing…';
  } else {
    checkBtn.disabled = false;
    checkBtn.classList.remove('loading');
    checkBtn.querySelector('.btn-spinner').hidden = true;
    checkBtn.querySelector('.btn-text').textContent = 'Check News';
  }
}

async function checkNews() {
  const text = newsInput.value.trim();

  // Client-side validation
  if (!text) {
    showError('Please paste a news article before clicking "Check News".');
    newsInput.focus();
    return;
  }
  if (text.split(/\s+/).length < 5) {
    showError('Text is too short. Please provide at least 5 words for a meaningful analysis.');
    return;
  }

  hideError();
  setLoading(true);
  resultSection.hidden = true;

  try {
    const response = await fetch('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    });

    const data = await response.json();

    if (!response.ok) {
      showError(data.error || 'Something went wrong. Please try again.');
      return;
    }

    renderResult(data, text);

  } catch (err) {
    console.error('Fetch error:', err);
    showError('Could not connect to the server. Please make sure the Flask app is running.');
  } finally {
    setLoading(false);
  }
}

// ─── Render Result ────────────────────────────────────────────────────────────
function renderResult(data, originalText) {
  const isReal = data.prediction === 'REAL';

  // Card styling
  resultSection.classList.remove('result-real', 'result-fake');
  resultSection.classList.add(isReal ? 'result-real' : 'result-fake');

  // Badge
  resultBadge.textContent = isReal ? '✅ Verified Analysis' : '🚨 Alert';
  resultBadge.className = `result-badge ${isReal ? 'badge-real' : 'badge-fake'}`;

  // Meta
  resultWords.textContent = `📄 ${data.word_count} words`;
  const now = new Date();
  resultTime.textContent = `🕐 ${now.toLocaleTimeString()}`;

  // Icon & verdict
  resultIcon.textContent = isReal ? '✅' : '❌';
  resultLabel.textContent = isReal ? 'Real News' : 'Fake News';
  resultLabel.className = `result-verdict ${isReal ? 'verdict-real' : 'verdict-fake'}`;

  const confText = data.confidence >= 85
    ? 'Very high confidence'
    : data.confidence >= 65
      ? 'Moderate confidence'
      : 'Low confidence — consider more context';

  resultDesc.textContent = isReal
    ? `This article appears to be genuine news. ${confText} in the classification.`
    : `This article shows characteristics of misinformation. ${confText} in the classification.`;

  // Probability bars (animated via CSS transition — reset first)
  realBar.style.width = '0%';
  fakeBar.style.width = '0%';
  realPct.textContent = '0%';
  fakePct.textContent = '0%';
  confidenceBar.style.width = '0%';
  confidenceValue.textContent = '0%';
  confidenceTrack.setAttribute('aria-valuenow', '0');

  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      realBar.style.width = `${data.real_probability}%`;
      fakeBar.style.width = `${data.fake_probability}%`;
      realPct.textContent = `${data.real_probability}%`;
      fakePct.textContent = `${data.fake_probability}%`;
      confidenceBar.style.width = `${data.confidence}%`;
      confidenceValue.textContent = `${data.confidence}%`;
      confidenceTrack.setAttribute('aria-valuenow', String(data.confidence));
    });
  });

  // Show result
  resultSection.hidden = false;
  resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

  // Add to history
  const snippet = originalText.length > 90
    ? originalText.slice(0, 90).trim() + '…'
    : originalText;

  addToHistory({
    prediction: data.prediction,
    confidence: data.confidence,
    words: data.word_count,
    snippet,
    fullText: originalText,
    time: new Date().toLocaleTimeString(),
  });
}

// ─── Keyboard shortcut: Ctrl+Enter / Cmd+Enter ───────────────────────────────
newsInput.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    e.preventDefault();
    checkNews();
  }
});

checkBtn.addEventListener('click', checkNews);

// ─── Helpers ──────────────────────────────────────────────────────────────────
function escapeHtml(text) {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// ─── Init ─────────────────────────────────────────────────────────────────────
initTheme();
loadHistory();
updateCounters();
