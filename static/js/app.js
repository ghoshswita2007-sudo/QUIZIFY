let selectedDifficulty = "Easy";
let currentQuiz = null;
let questions = [];
let answers = [];
let questionIndex = 0;
let timerInterval = null;
let timeLeft = 15;
let studentName = localStorage.getItem("quizify_student") || "";

const $ = (id) => document.getElementById(id);
$("student").value = studentName;

function showView(name) {
  document.querySelectorAll(".view").forEach(v => v.classList.remove("active-view"));
  $(name + "-view").classList.add("active-view");
  document.querySelectorAll(".nav-link").forEach(b => b.classList.toggle("active", b.dataset.view === name));
  window.scrollTo({top:0, behavior:"smooth"});
  if (name === "dashboard") loadDashboard();
  if (name === "materials") loadMaterials();
}
document.querySelectorAll("[data-view]").forEach(btn => btn.addEventListener("click", () => showView(btn.dataset.view)));
document.querySelectorAll(".difficulty").forEach(btn => btn.addEventListener("click", () => {
  selectedDifficulty = btn.dataset.level;
  document.querySelectorAll(".difficulty").forEach(b => b.classList.toggle("selected", b === btn));
}));

function toast(message) {
  $("toast").textContent = message;
  $("toast").classList.add("show");
  setTimeout(() => $("toast").classList.remove("show"), 2600);
}

$("start-btn").addEventListener("click", startQuiz);
async function startQuiz() {
  const name = $("student").value.trim();
  const course = $("course").value;
  if (!name) return toast("Please enter your name to continue.");
  if (!course) return toast("Please select your programme first.");
  studentName = name;
  localStorage.setItem("quizify_student", name);
  const btn = $("start-btn");
  btn.disabled = true; btn.innerHTML = "Preparing your quiz…";
  try {
    const res = await fetch("/api/start", {method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({student:name, course, difficulty:selectedDifficulty})});
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Could not start quiz.");
    currentQuiz = data.quiz_id; questions = data.questions; answers = Array(10).fill(null); questionIndex = 0;
    $("quiz-course").textContent = course;
    $("quiz-level").textContent = selectedDifficulty.toUpperCase();
    toast(data.source === "AI-generated" ? "Your fresh AI quiz is ready!" : "Randomized practice quiz ready!");
    showView("quiz"); renderQuestion();
  } catch(e) { toast(e.message); }
  finally { btn.disabled = false; btn.innerHTML = 'Start your quiz <span>↗</span>'; }
}

function renderQuestion() {
  clearInterval(timerInterval);
  const q = questions[questionIndex];
  const n = questionIndex + 1;
  $("question-count").textContent = `QUESTION ${String(n).padStart(2,"0")} / 10`;
  $("progress-percent").textContent = `${n*10}% COMPLETE`;
  $("progress-fill").style.width = `${n*10}%`;
  $("aside-number").textContent = `${String(n).padStart(2,"0")} / 10`;
  $("question-topic").textContent = (q.topic || "GENERAL").toUpperCase();
  $("question-text").textContent = q.question;
  $("options").innerHTML = "";
  $("little-dots").innerHTML = Array.from({length:10},(_,i)=>`<span class="${i < n ? "done":""}"></span>`).join("");
  q.options.forEach((option,i) => {
    const button = document.createElement("button");
    button.className = "option" + (answers[questionIndex] === option ? " selected" : "");
    button.innerHTML = `<span class="option-letter">${String.fromCharCode(65+i)}</span><span></span>`;
    button.querySelector("span:last-child").textContent = option;
    button.addEventListener("click", () => selectAnswer(option));
    $("options").appendChild(button);
  });
  timeLeft = 15; updateTimer();
  timerInterval = setInterval(() => {
    timeLeft--; updateTimer();
    if (timeLeft <= 0) { clearInterval(timerInterval); nextQuestion(); }
  }, 1000);
}
function updateTimer() {
  $("time-left").textContent = timeLeft;
  $("timer").classList.toggle("urgent", timeLeft <= 5);
}
function selectAnswer(option) {
  if (answers[questionIndex] !== null) return;
  answers[questionIndex] = option;
  document.querySelectorAll(".option").forEach(b => {
    b.disabled = true;
    if (b.querySelector("span:last-child").textContent === option) b.classList.add("selected");
  });
  clearInterval(timerInterval);
  setTimeout(nextQuestion, 450);
}
function nextQuestion() {
  clearInterval(timerInterval);
  if (questionIndex < 9) { questionIndex++; renderQuestion(); }
  else submitQuiz();
}
$("exit-quiz").addEventListener("click", () => {
  clearInterval(timerInterval);
  if (confirm("Exit this quiz? Your current attempt will not be saved.")) showView("home");
  else renderQuestion();
});

async function submitQuiz() {
  clearInterval(timerInterval);
  $("question-text").textContent = "Calculating your result…";
  $("options").innerHTML = '<div class="empty-state">Preparing your performance report ✦</div>';
  try {
    const res = await fetch("/api/submit", {method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({quiz_id:currentQuiz, answers})});
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Could not submit quiz.");
    renderResults(data); showView("result");
  } catch(e) { toast(e.message); showView("home"); }
}
function renderResults(data) {
  $("result-title").textContent = data.perfect ? "Absolutely brilliant!" : data.percentage >= 80 ? "Excellent work!" : data.percentage >= 60 ? "Good progress!" : "Every attempt counts.";
  $("result-feedback").textContent = data.feedback;
  $("score-value").textContent = `${data.score}/${data.total}`;
  $("percentage").textContent = `${data.percentage}%`;
  $("correct-count").textContent = data.score;
  $("wrong-count").textContent = data.total - data.score;
  $("score-ring").style.background = `conic-gradient(#a18aff ${data.percentage*3.6}deg,#252b40 0deg)`;
  $("perfect-banner").classList.toggle("hidden", !data.perfect);
  $("result-medal").textContent = data.perfect ? "🏆" : "✦";
  $("weak-topics").innerHTML = data.weak_topics.length
    ? data.weak_topics.map(t=>`<span class="topic-pill">${escapeHtml(t)}</span>`).join("")
    : '<span class="topic-good">No weak topics identified in this attempt. Keep it up!</span>';
  $("explanations").innerHTML = data.explanations.map((item,i)=>`<div class="explanation-item"><b>${i+1}. ${escapeHtml(item.question)}</b><p><strong>Correct answer:</strong> ${escapeHtml(item.correct_answer)}<br>${escapeHtml(item.explanation)}</p></div>`).join("");
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
$("retry-btn").addEventListener("click", () => showView("home"));

async function loadDashboard() {
  $("dashboard-date").textContent = new Date().toLocaleDateString(undefined,{weekday:"long",day:"numeric",month:"short",year:"numeric"});
  const res = await fetch(`/api/dashboard?student=${encodeURIComponent(studentName || "Learner")}`);
  const data = await res.json();
  $("total-attempts").textContent = data.attempts;
  $("average-score").textContent = `${data.average}%`;
  $("best-score").textContent = `${data.best}%`;
  $("weekly-chart").innerHTML = data.chart.map(d=>`<div class="bar-column"><span class="bar-value">${d.attempts ? d.score+"%" : "—"}</span><div class="bar-track"><div class="bar-fill" style="height:${d.score}%"></div></div><span class="bar-day">${d.day}</span></div>`).join("");
  $("recent-results").innerHTML = data.recent.length ? data.recent.map(r=>`<div class="recent-row"><b>${escapeHtml(r.course)}</b><span>${r.difficulty}</span><span>${r.score}/${r.total}</span><b class="${r.percentage>=60?"score-good":""}">${r.percentage}%</b></div>`).join("") : '<div class="empty-state">Your quiz attempts will appear here. Start your first quiz to begin tracking progress.</div>';
}
async function loadMaterials() {
  const res = await fetch("/api/materials");
  const data = await res.json();
  const icons = ["⌘","◈","▤","✧","▥","◎"];
  $("materials-grid").innerHTML = data.map((m,i)=>`<article class="material-card"><div class="material-icon">${icons[i%icons.length]}</div><small>${escapeHtml(m.course.toUpperCase())}</small><h3>${escapeHtml(m.title)}</h3><p>${escapeHtml(m.description)}</p><a href="${m.url}" target="_blank" rel="noopener noreferrer">Explore resource ↗</a></article>`).join("");
}
