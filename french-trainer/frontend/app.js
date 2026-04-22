/* ── State ── */
const state = {
  level: localStorage.getItem("ft_level") || "A1",
  dayCount: parseInt(localStorage.getItem("ft_dayCount") || "1"),
  errors: JSON.parse(localStorage.getItem("ft_errors") || "[]"),
  history: JSON.parse(localStorage.getItem("ft_history") || "[]"),
  currentTranscription: "",
  currentExerciseContext: "",
  currentExercise: null,
  isRecording: false,
  recognition: null,
  usingText: false,
};

const RING_C = 251.33; // 2π × 40

/* ── Init ── */
window.addEventListener("DOMContentLoaded", () => {
  document.getElementById("levelSelect").value = state.level;
  document.getElementById("sessionCount").textContent = state.dayCount;
  initSpeechRecognition();
  loadExercise();
  renderHistory();
});

/* ── Tab switching ── */
function switchTab(name) {
  document.querySelectorAll(".tab-pane").forEach((el) => el.classList.remove("active"));
  document.querySelectorAll(".tab-btn").forEach((el) => el.classList.remove("active"));
  document.getElementById("tab-" + name).classList.add("active");
  document.querySelector(`[data-tab="${name}"]`).classList.add("active");
  if (name === "history") renderHistory();
}

function goToPractice() {
  switchTab("practice");
}

/* ── Level ── */
function onLevelChange(value) {
  state.level = value;
  localStorage.setItem("ft_level", value);
}

/* ── Exercise Loading ── */
async function loadExercise(force = false) {
  document.getElementById("exerciseLoading").classList.remove("hidden");
  document.getElementById("exerciseContent").classList.add("hidden");
  document.getElementById("exerciseActions").classList.add("hidden");

  try {
    const res = await fetch("/api/exercise", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_level: state.level,
        previous_errors: state.errors.slice(-8),
        day_number: state.dayCount,
      }),
    });

    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    state.currentExercise = data;
    renderExercise(data);
  } catch (err) {
    showError("exerciseContent", "Erro ao carregar exercício: " + err.message);
  } finally {
    document.getElementById("exerciseLoading").classList.add("hidden");
  }
}

function renderExercise(data) {
  const el = document.getElementById("exerciseContent");

  // Build free speech context for practice tab
  state.currentExerciseContext = `Tema: ${data.theme} (${data.theme_pt}). ${data.free_speech_prompt}`;
  document.getElementById("practicePromptText").textContent = state.currentExerciseContext;

  el.innerHTML = `
    <div class="exercise-theme-header">
      <span class="theme-badge">Sessão ${data.day}</span>
      <div class="theme-titles">
        <h2>${data.theme}</h2>
        <p>${data.theme_pt}</p>
      </div>
    </div>

    <div class="exercise-card">
      <h3>Foco de hoje</h3>
      <p class="explanation-text">${escHtml(data.explanation)}</p>
      <div class="grammar-focus-row">
        <span class="gf-pill">📌 ${escHtml(data.grammar_focus)}</span>
        <span class="pt-pill">🇧🇷 ${escHtml(data.portuguese_tip)}</span>
      </div>
    </div>

    <div class="exercise-card">
      <h3>Aquecimento — ${escHtml(data.warm_up.instruction)}</h3>
      <div class="warmup-list">
        ${data.warm_up.items.map((i) => `<div class="warmup-item">${escHtml(i)}</div>`).join("")}
      </div>
    </div>

    <div class="exercise-card">
      <h3>Exercícios</h3>
      <div class="exercise-list">
        ${data.exercises.map((ex) => renderExItem(ex)).join("")}
      </div>
    </div>

    ${
      data.free_speech_prompt
        ? `<div class="free-speech-card">
             <h3>🎙️ Produção livre</h3>
             <p>${escHtml(data.free_speech_prompt)}</p>
           </div>`
        : ""
    }

    <div class="exercise-card">
      <h3>Vocabulário do dia</h3>
      <div class="vocab-grid">
        ${(data.vocabulary || []).map((v) => `
          <div class="vocab-item">
            <div class="vocab-word">${escHtml(v.word)}</div>
            <div class="vocab-ipa">${escHtml(v.ipa || "")}</div>
            <div class="vocab-pt">${escHtml(v.pt)}</div>
            <div class="vocab-ex">${escHtml(v.example || "")}</div>
          </div>
        `).join("")}
      </div>
    </div>
  `;

  el.classList.remove("hidden");
  document.getElementById("exerciseActions").classList.remove("hidden");
}

function renderExItem(ex) {
  const typeLabel = { translate: "Traduzir", complete: "Completar", transform: "Transformar", free_speech: "Falar livremente" };
  const typeBadge = `<span class="ex-type-badge type-${ex.type}">${typeLabel[ex.type] || ex.type}</span>`;
  const answer = ex.model_answer
    ? `<div class="ex-answer"><strong>Modelo:</strong> ${escHtml(ex.model_answer)}</div>`
    : "";
  return `
    <div class="ex-item">
      <div class="ex-number">Exercício ${ex.number} ${typeBadge}</div>
      <div class="ex-instruction">${escHtml(ex.instruction)}</div>
      <div class="ex-prompt">${escHtml(ex.prompt)}</div>
      ${ex.hint ? `<div class="ex-hint">💡 ${escHtml(ex.hint)}</div>` : ""}
      ${answer}
    </div>
  `;
}

/* ── Speech Recognition ── */
function initSpeechRecognition() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    document.getElementById("recordBtn").disabled = true;
    document.getElementById("recordBtn").title = "Use Chrome para reconhecimento de voz";
    return;
  }

  state.recognition = new SR();
  state.recognition.lang = "fr-FR";
  state.recognition.continuous = true;
  state.recognition.interimResults = true;

  let finalTranscript = "";

  state.recognition.onresult = (event) => {
    let interim = "";
    for (let i = event.resultIndex; i < event.results.length; i++) {
      if (event.results[i].isFinal) {
        finalTranscript += event.results[i][0].transcript + " ";
      } else {
        interim += event.results[i][0].transcript;
      }
    }
    state.currentTranscription = finalTranscript.trim();
    const box = document.getElementById("transcriptBox");
    box.innerHTML =
      (finalTranscript ? `<span>${escHtml(finalTranscript)}</span>` : "") +
      (interim ? `<span class="interim-text">${escHtml(interim)}</span>` : "");
    if (!finalTranscript && !interim) {
      box.innerHTML = '<p class="placeholder-text">Sua fala em francês aparecerá aqui…</p>';
    }
    updateAnalyzeBtn();
  };

  state.recognition.onerror = (event) => {
    if (event.error === "no-speech") return;
    console.error("Speech error:", event.error);
    stopRecording();
    showToast("Erro no reconhecimento: " + event.error);
  };

  // Auto-restart so recording stays continuous until user stops
  state.recognition.onend = () => {
    if (state.isRecording) {
      try { state.recognition.start(); } catch (_) {}
    }
  };

  // Store so we can reset
  state._getFinalTranscript = () => finalTranscript;
  state._resetFinal = () => { finalTranscript = ""; };
}

function toggleRecording() {
  if (state.isRecording) {
    stopRecording();
  } else {
    startRecording();
  }
}

function startRecording() {
  if (!state.recognition) {
    showToast("Reconhecimento de voz não disponível. Use Chrome.");
    return;
  }
  state._resetFinal();
  state.currentTranscription = "";
  document.getElementById("transcriptBox").innerHTML =
    '<p class="placeholder-text">Ouvindo… fale em francês 🎙️</p>';

  state.isRecording = true;
  state.recognition.start();

  const btn = document.getElementById("recordBtn");
  btn.classList.add("recording");
  document.getElementById("recordBtnLabel").textContent = "Gravando… clique para parar";
  document.getElementById("transcriptBox").classList.add("recording");
  document.getElementById("clearBtn").style.display = "none";
}

function stopRecording() {
  if (!state.isRecording) return;
  state.isRecording = false;
  state.recognition.stop();

  const btn = document.getElementById("recordBtn");
  btn.classList.remove("recording");
  document.getElementById("recordBtnLabel").textContent = "Clique para falar em francês";
  document.getElementById("transcriptBox").classList.remove("recording");

  if (state.currentTranscription) {
    document.getElementById("clearBtn").style.display = "inline-flex";
  }
  updateAnalyzeBtn();
}

function clearTranscription() {
  state.currentTranscription = "";
  state._resetFinal();
  document.getElementById("transcriptBox").innerHTML =
    '<p class="placeholder-text">Sua fala em francês aparecerá aqui…</p>';
  document.getElementById("analyzeBtn").disabled = true;
  document.getElementById("clearBtn").style.display = "none";
  document.getElementById("feedbackSection").classList.add("hidden");
}

function updateAnalyzeBtn() {
  const hasText = state.currentTranscription.trim().length > 0 ||
    (state.usingText && document.getElementById("textInput").value.trim().length > 0);
  document.getElementById("analyzeBtn").disabled = !hasText;
}

/* ── Text input fallback ── */
function showTextInput() {
  state.usingText = true;
  document.getElementById("textInputArea").classList.remove("hidden");
  document.getElementById("recordBtn").disabled = true;
  document.getElementById("textInput").focus();
}

function hideTextInput() {
  state.usingText = false;
  document.getElementById("textInputArea").classList.add("hidden");
  document.getElementById("recordBtn").disabled = false;
  state.currentTranscription = "";
  updateAnalyzeBtn();
}

function onTextInput(value) {
  state.currentTranscription = value;
  updateAnalyzeBtn();
}

/* ── Analysis ── */
async function analyzeTranscription() {
  let text = state.currentTranscription.trim();
  if (state.usingText) {
    text = document.getElementById("textInput").value.trim();
  }
  if (!text) return;

  const btn = document.getElementById("analyzeBtn");
  btn.disabled = true;
  btn.textContent = "⏳ Analisando…";

  // Hide previous feedback
  document.getElementById("feedbackSection").classList.add("hidden");

  try {
    const res = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        transcription: text,
        exercise_context: state.currentExerciseContext,
        user_level: state.level,
        previous_errors: state.errors.slice(-6),
      }),
    });

    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    renderFeedback(data, text);
    saveSession(text, data);
  } catch (err) {
    showToast("Erro na análise: " + err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = "✨ Analisar minha resposta";
  }
}

function renderFeedback(data, original) {
  // Scores
  const scores = data.scores || {};
  const g = scores.grammar ?? 0;
  const p = scores.pronunciation_estimate ?? 0;
  const c = scores.comprehension ?? 0;

  setScore("Grammar", g, data.score_explanations?.grammar || "");
  setScore("Pronunciation", p, data.score_explanations?.pronunciation_estimate || "");
  setScore("Comprehension", c, data.score_explanations?.comprehension || "");

  // Correction rows
  document.getElementById("corrOriginal").textContent = original;
  document.getElementById("corrMarked").innerHTML = data.html_correction || escHtml(data.corrected_text || "");
  document.getElementById("corrFixed").textContent = data.corrected_text || "";

  // Error annotations
  const errors = data.error_annotations || [];
  const errorsBlock = document.getElementById("errorsBlock");
  if (errors.length === 0) {
    errorsBlock.classList.add("hidden");
  } else {
    errorsBlock.classList.remove("hidden");
    document.getElementById("errorsList").innerHTML = errors.map((e) => `
      <div class="error-item type-${e.type || "grammar"}">
        <div class="error-type-dot"></div>
        <div class="error-content">
          <div class="error-pair">
            <span class="error-wrong">${escHtml(e.wrong)}</span>
            <span class="error-arrow">→</span>
            <span class="error-correct">${escHtml(e.correct)}</span>
            <span class="error-badge badge-${e.type || "grammar"}">${labelType(e.type)}</span>
          </div>
          <div class="error-explain">${escHtml(e.explanation)}</div>
        </div>
      </div>
    `).join("");
  }

  // Patterns
  const patterns = data.patterns || [];
  if (patterns.length === 0) {
    document.getElementById("patternsCol").classList.add("hidden");
  } else {
    document.getElementById("patternsCol").classList.remove("hidden");
    document.getElementById("patternsList").innerHTML =
      patterns.map((p) => `<li>${escHtml(p)}</li>`).join("");
  }

  // Encouragement & next focus
  document.getElementById("encouragementText").textContent = data.encouragement || "";
  document.getElementById("nextFocusText").textContent = data.next_focus || "";

  document.getElementById("feedbackSection").classList.remove("hidden");
  document.getElementById("feedbackSection").scrollIntoView({ behavior: "smooth", block: "start" });
}

function setScore(name, score, explain) {
  const offset = RING_C * (1 - score / 10);
  const ring = document.getElementById("ring" + name);
  const num = document.getElementById("num" + name);
  const card = document.getElementById("card" + name);

  ring.style.strokeDashoffset = offset;
  num.textContent = score;

  // Color class
  card.classList.remove("score-high", "score-mid", "score-low");
  if (score >= 8) card.classList.add("score-high");
  else if (score >= 5) card.classList.add("score-mid");
  else card.classList.add("score-low");

  document.getElementById("explain" + name).textContent = explain;
}

function clearFeedback() {
  document.getElementById("feedbackSection").classList.add("hidden");
  clearTranscription();
  if (state.usingText) document.getElementById("textInput").value = "";
}

/* ── Session Persistence ── */
function saveSession(transcription, feedback) {
  // Collect new errors
  const newErrors = (feedback.error_annotations || []).map((e) => e.wrong).filter(Boolean);
  state.errors = [...new Set([...state.errors, ...newErrors])].slice(-20);
  localStorage.setItem("ft_errors", JSON.stringify(state.errors));

  // Increment day
  state.dayCount++;
  localStorage.setItem("ft_dayCount", state.dayCount.toString());
  document.getElementById("sessionCount").textContent = state.dayCount;

  // Save history entry
  const entry = {
    date: new Date().toISOString(),
    level: state.level,
    transcription,
    scores: feedback.scores || {},
    corrected: feedback.corrected_text || "",
  };
  state.history.unshift(entry);
  state.history = state.history.slice(0, 30);
  localStorage.setItem("ft_history", JSON.stringify(state.history));
}

/* ── History ── */
function renderHistory() {
  const el = document.getElementById("historyContent");
  if (state.history.length === 0) {
    el.innerHTML = `<div class="empty-state"><p>🏁 Seu histórico de sessões aparecerá aqui.</p><p class="muted">Pratique e analise uma resposta para registrar sua primeira sessão.</p></div>`;
    return;
  }

  el.innerHTML = state.history.map((h) => {
    const d = new Date(h.date);
    const dateStr = d.toLocaleDateString("pt-BR", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });
    const g = h.scores?.grammar ?? "—";
    const p = h.scores?.pronunciation_estimate ?? "—";
    const c = h.scores?.comprehension ?? "—";
    return `
      <div class="history-item">
        <div class="history-meta">
          <span class="history-date">${dateStr}</span>
          <span class="history-level">${h.level}</span>
        </div>
        <div class="history-scores">
          <span class="h-score">Gramática <strong>${g}/10</strong></span>
          <span class="h-score">Pronúncia <strong>${p}/10</strong></span>
          <span class="h-score">Compreensão <strong>${c}/10</strong></span>
        </div>
        <p class="history-text">"${escHtml(h.transcription)}"</p>
      </div>
    `;
  }).join("");
}

function clearHistory() {
  if (!confirm("Tem certeza que deseja limpar todo o histórico e erros salvos?")) return;
  state.history = [];
  state.errors = [];
  state.dayCount = 1;
  localStorage.removeItem("ft_history");
  localStorage.removeItem("ft_errors");
  localStorage.setItem("ft_dayCount", "1");
  document.getElementById("sessionCount").textContent = "1";
  renderHistory();
  showToast("Histórico limpo.");
}

/* ── Helpers ── */
function escHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function labelType(type) {
  const map = { grammar: "Gramática", vocabulary: "Vocabulário", structure: "Estrutura", word_order: "Ordem" };
  return map[type] || type;
}

function showToast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), 3500);
}

function showError(containerId, msg) {
  const el = document.getElementById(containerId);
  el.innerHTML = `<div class="empty-state"><p style="color:var(--danger)">⚠️ ${escHtml(msg)}</p></div>`;
  el.classList.remove("hidden");
}
