"use strict";

// ---------- IndexedDB blob store (whole-db export/import persistence) ----------

const IDB_NAME = "jgrammar";
const IDB_STORE = "state";
const IDB_KEY = "main";

function idbOpen() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(IDB_NAME, 1);
    req.onupgradeneeded = () => req.result.createObjectStore(IDB_STORE);
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function idbGet() {
  const conn = await idbOpen();
  return new Promise((resolve, reject) => {
    const tx = conn.transaction(IDB_STORE, "readonly");
    const req = tx.objectStore(IDB_STORE).get(IDB_KEY);
    req.onsuccess = () => resolve(req.result || null);
    req.onerror = () => reject(req.error);
  });
}

async function idbPut(value) {
  const conn = await idbOpen();
  return new Promise((resolve, reject) => {
    const tx = conn.transaction(IDB_STORE, "readwrite");
    tx.objectStore(IDB_STORE).put(value, IDB_KEY);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

async function idbClear() {
  const conn = await idbOpen();
  return new Promise((resolve, reject) => {
    const tx = conn.transaction(IDB_STORE, "readwrite");
    tx.objectStore(IDB_STORE).delete(IDB_KEY);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

// ---------- sql.js wrapper ----------

let db = null;

function queryAll(sql, params = []) {
  const stmt = db.prepare(sql);
  if (params.length) stmt.bind(params);
  const rows = [];
  while (stmt.step()) rows.push(stmt.getAsObject());
  stmt.free();
  return rows;
}

function run(sql, params = []) {
  const stmt = db.prepare(sql);
  if (params.length) stmt.bind(params);
  stmt.step();
  stmt.free();
}

async function persist() {
  await idbPut(db.export());
}

async function initDb() {
  const SQL = await initSqlJs({ locateFile: (f) => "vendor/" + f });
  const saved = await idbGet();
  if (saved) {
    db = new SQL.Database(new Uint8Array(saved));
  } else {
    const buf = await fetch("db/content.db").then((r) => r.arrayBuffer());
    db = new SQL.Database(new Uint8Array(buf));
    await persist();
  }
}

function todayISO() {
  return new Date().toISOString().slice(0, 10);
}

// ---------- view switching + history ----------

const views = ["browse", "review", "quiz", "progress"];
let currentView = "browse";

function go(state) {
  history.pushState(state, "");
  applyState(state);
}

function applyState(state) {
  currentView = state.view;
  for (const v of views) {
    document.getElementById("view-" + v).classList.toggle("active", v === state.view);
  }
  for (const btn of document.querySelectorAll("#main-nav button")) {
    btn.classList.toggle("active", btn.dataset.view === state.view);
  }
  if (state.view === "browse") {
    renderBrowseTree(state.gpId || null);
    if (state.screen === "detail") renderBrowseDetail(state.gpId, false);
    else renderBrowseEmpty();
  }
  if (state.view === "review") renderReview();
  if (state.view === "quiz") renderQuizSetup();
  if (state.view === "progress") renderProgress();
}

function showView(name) {
  go({ view: name });
}

window.addEventListener("popstate", (e) => {
  applyState(e.state || { view: "browse", screen: "chapters" });
});

// ---------- Browse ----------

let treeOpenChapters = null;
let browseTreeBuilt = false;

function renderBrowseTree(activeGpId) {
  const treeEl = document.getElementById("browse-tree");
  const chapters = queryAll("SELECT id, number, title FROM chapters ORDER BY number");
  const points = queryAll(
    "SELECT id, chapter_id, section, title, pattern FROM grammar_points ORDER BY sort_order"
  );

  if (treeOpenChapters === null) {
    treeOpenChapters = new Set(chapters.map((c) => c.id));
  }
  if (activeGpId) {
    const activeChapterId = points.find((p) => p.id === activeGpId)?.chapter_id;
    if (activeChapterId) treeOpenChapters.add(activeChapterId);
  }

  if (!browseTreeBuilt) {
    treeEl.innerHTML = chapters
      .map((c) => {
        const gps = points.filter((p) => p.chapter_id === c.id);
        return (
          `<div class="tree-chapter" data-chapter-id="${c.id}">` +
          `<div class="tree-chapter-head"><span class="twist">▸</span>${c.number}. ${escapeHtml(c.title)}</div>` +
          `<ul class="tree-gp-list">` +
          gps
            .map(
              (p) =>
                `<li class="tree-gp" data-id="${p.id}"><span class="section">${p.section}</span>${escapeHtml(p.title)}</li>`
            )
            .join("") +
          `</ul>` +
          `</div>`
        );
      })
      .join("");

    treeEl.querySelectorAll(".tree-chapter-head").forEach((head) => {
      head.addEventListener("click", () => {
        const chapterEl = head.closest(".tree-chapter");
        const chapterId = Number(chapterEl.dataset.chapterId);
        if (treeOpenChapters.has(chapterId)) treeOpenChapters.delete(chapterId);
        else treeOpenChapters.add(chapterId);
        updateTreeOpenState();
      });
    });
    treeEl.querySelectorAll(".tree-gp").forEach((li) => {
      li.addEventListener("click", () => renderBrowseDetail(Number(li.dataset.id)));
    });
    browseTreeBuilt = true;
  }

  updateTreeOpenState();
  treeEl.querySelectorAll(".tree-gp").forEach((li) => {
    li.classList.toggle("active", Number(li.dataset.id) === activeGpId);
  });
  if (activeGpId) {
    const activeLi = treeEl.querySelector(`.tree-gp[data-id="${activeGpId}"]`);
    if (activeLi) activeLi.scrollIntoView({ block: "nearest" });
  }
}

function updateTreeOpenState() {
  document.querySelectorAll("#browse-tree .tree-chapter").forEach((chapterEl) => {
    chapterEl.classList.toggle("open", treeOpenChapters.has(Number(chapterEl.dataset.chapterId)));
  });
}

function renderBrowseEmpty() {
  document.getElementById("browse-content").innerHTML =
    `<div class="empty">Pick a grammar point from the list on the left.</div>`;
}

function renderBrowseDetail(gpId, push = true) {
  if (push) return go({ view: "browse", screen: "detail", gpId });
  const gp = queryAll("SELECT * FROM grammar_points WHERE id=?", [gpId])[0];
  const vocab = queryAll(
    `SELECT v.term, v.reading, v.meaning FROM grammar_point_vocab gpv
     JOIN vocabulary v ON v.id = gpv.vocab_id WHERE gpv.grammar_point_id=?`,
    [gpId]
  );
  const examples = queryAll(
    "SELECT jp, en FROM examples WHERE grammar_point_id=? ORDER BY sort_order",
    [gpId]
  );
  const el = document.getElementById("browse-content");
  el.innerHTML =
    `<div class="crumbs">${gp.section}</div>` +
    `<div class="card">` +
    (gp.pattern ? `<div class="pattern">${escapeHtml(gp.pattern)}</div>` : `<div class="pattern">${escapeHtml(gp.title)}</div>`) +
    (gp.meaning ? `<div class="meaning">${escapeHtml(gp.meaning)}</div>` : "") +
    (gp.formality ? `<span class="formality">${escapeHtml(gp.formality)}</span>` : "") +
    (gp.prose ? `<div class="prose">${escapeHtml(gp.prose)}</div>` : "") +
    (gp.note ? `<div class="note">${escapeHtml(gp.note)}</div>` : "") +
    `</div>` +
    (vocab.length
      ? `<div class="card"><strong>Vocabulary</strong>` +
        vocab
          .map(
            (v) =>
              `<div class="vocab-row"><span class="term">${escapeHtml(v.term)}</span><span class="reading">${escapeHtml(v.reading || "")}</span><span>${escapeHtml(v.meaning || "")}</span></div>`
          )
          .join("") +
        `</div>`
      : "") +
    (examples.length
      ? `<div class="card"><strong>Examples</strong>` +
        examples
          .map(
            (e) =>
              `<div style="margin-top:0.5rem"><div class="example-jp">${escapeHtml(e.jp)}</div>` +
              (e.en ? `<div class="example-en">${escapeHtml(e.en)}</div>` : "") +
              `</div>`
          )
          .join("") +
        `</div>`
      : "");
}

// ---------- Review (SRS flashcards) ----------

let reviewQueue = [];
let reviewIndex = 0;
let reviewRevealed = false;

function renderReview() {
  reviewQueue = queryAll(
    `SELECT gp.id, gp.section, gp.title, gp.pattern, gp.meaning, gp.formality, gp.prose, gp.note,
            s.ease, s.interval_days, s.reps, s.lapses
     FROM grammar_points gp
     LEFT JOIN srs_state s ON s.grammar_point_id = gp.id
     WHERE gp.pattern IS NOT NULL AND (s.due_date IS NULL OR s.due_date <= ?)
     ORDER BY (s.due_date IS NULL) ASC, s.due_date ASC
     LIMIT 200`,
    [todayISO()]
  );
  reviewIndex = 0;
  renderReviewCard();
}

function renderReviewCard() {
  const el = document.getElementById("review-content");
  if (reviewIndex >= reviewQueue.length) {
    el.innerHTML = `<div class="empty">No cards due. Nice work.</div>`;
    return;
  }
  const gp = reviewQueue[reviewIndex];
  reviewRevealed = false;
  el.innerHTML =
    `<div class="muted">${reviewIndex + 1} / ${reviewQueue.length} due</div>` +
    `<div class="card flash" id="flash-card">` +
    `<div class="front">${escapeHtml(gp.pattern)}</div>` +
    `<div class="back" style="display:none">` +
    (gp.meaning ? `<div class="meaning">${escapeHtml(gp.meaning)}</div>` : "") +
    (gp.formality ? `<span class="formality">${escapeHtml(gp.formality)}</span>` : "") +
    (gp.prose ? `<div class="prose">${escapeHtml(gp.prose)}</div>` : "") +
    `</div>` +
    `<button class="primary" id="reveal-btn" style="margin-top:1.5rem">Show answer</button>` +
    `<div class="rate-row" id="rate-row" style="display:none">` +
    `<button class="rate-again" data-r="0">Again</button>` +
    `<button class="rate-hard" data-r="1">Hard</button>` +
    `<button class="rate-good" data-r="2">Good</button>` +
    `<button class="rate-easy" data-r="3">Easy</button>` +
    `</div>` +
    `</div>`;
  document.getElementById("reveal-btn").addEventListener("click", () => {
    reviewRevealed = true;
    el.querySelector(".back").style.display = "block";
    document.getElementById("reveal-btn").style.display = "none";
    document.getElementById("rate-row").style.display = "flex";
  });
  el.querySelectorAll("#rate-row button").forEach((btn) => {
    btn.addEventListener("click", () => {
      gradeCard(gp.id, Number(btn.dataset.r), gp);
    });
  });
}

function gradeCard(gpId, rating, gp) {
  const state = {
    ease: gp.ease ?? 2.5,
    interval_days: gp.interval_days ?? 0,
    reps: gp.reps ?? 0,
    lapses: gp.lapses ?? 0,
  };
  state.reps += 1;
  if (rating === 0) {
    state.lapses += 1;
    state.interval_days = 0;
    state.ease = Math.max(1.3, state.ease - 0.2);
  } else {
    if (state.reps === 1) state.interval_days = 1;
    else if (state.reps === 2) state.interval_days = 6;
    else state.interval_days = Math.round(state.interval_days * state.ease) || 1;
    if (rating === 1) state.ease = Math.max(1.3, state.ease - 0.15);
    else if (rating === 3) state.ease = state.ease + 0.15;
  }
  const due = new Date();
  due.setDate(due.getDate() + (rating === 0 ? 0 : Math.max(state.interval_days, 1)));
  const dueDate = due.toISOString().slice(0, 10);

  run(
    `INSERT INTO srs_state (grammar_point_id, ease, interval_days, due_date, reps, lapses)
     VALUES (?,?,?,?,?,?)
     ON CONFLICT(grammar_point_id) DO UPDATE SET
       ease=excluded.ease, interval_days=excluded.interval_days,
       due_date=excluded.due_date, reps=excluded.reps, lapses=excluded.lapses`,
    [gpId, state.ease, state.interval_days, dueDate, state.reps, state.lapses]
  );
  persist();
  reviewIndex += 1;
  renderReviewCard();
}

// ---------- Quiz ----------

let quizQueue = [];
let quizIndex = 0;
let quizScore = 0;
let quizAnswered = false;

function renderQuizSetup() {
  const chapters = queryAll("SELECT id, number, title FROM chapters ORDER BY number");
  const el = document.getElementById("quiz-content");
  el.innerHTML =
    `<div class="card">` +
    `<label>Chapter: <select id="quiz-chapter"><option value="">All</option>` +
    chapters.map((c) => `<option value="${c.id}">${c.number}. ${escapeHtml(c.title)}</option>`).join("") +
    `</select></label>` +
    `<div class="actions-row"><button class="primary" id="quiz-start">Start quiz (10 questions)</button></div>` +
    `</div>`;
  document.getElementById("quiz-start").addEventListener("click", () => {
    const chapterId = document.getElementById("quiz-chapter").value;
    startQuiz(chapterId ? Number(chapterId) : null);
  });
}

function startQuiz(chapterId) {
  const sql = chapterId
    ? `SELECT e.id, e.grammar_point_id, e.type, e.prompt, e.answer, e.options
       FROM exercises e JOIN grammar_points gp ON gp.id = e.grammar_point_id
       WHERE gp.chapter_id = ? ORDER BY RANDOM() LIMIT 10`
    : `SELECT id, grammar_point_id, type, prompt, answer, options FROM exercises ORDER BY RANDOM() LIMIT 10`;
  quizQueue = chapterId ? queryAll(sql, [chapterId]) : queryAll(sql);
  quizIndex = 0;
  quizScore = 0;
  renderQuizQuestion();
}

function renderQuizQuestion() {
  const el = document.getElementById("quiz-content");
  if (quizQueue.length === 0) {
    el.innerHTML = `<div class="empty">No exercises found for that scope.</div>`;
    return;
  }
  if (quizIndex >= quizQueue.length) {
    el.innerHTML =
      `<div class="card"><h2>Score: ${quizScore} / ${quizQueue.length}</h2>` +
      `<button class="primary" id="quiz-again">Back to setup</button></div>`;
    document.getElementById("quiz-again").addEventListener("click", renderQuizSetup);
    return;
  }
  const q = quizQueue[quizIndex];
  quizAnswered = false;
  let body;
  if (q.type === "mc") {
    const options = JSON.parse(q.options);
    body =
      `<div class="quiz-options">` +
      options.map((o) => `<button data-opt="${escapeHtml(o)}">${escapeHtml(o)}</button>`).join("") +
      `</div>`;
  } else {
    body =
      `<input type="text" class="quiz-input" id="quiz-text-input" autocomplete="off">` +
      `<div class="actions-row"><button class="primary" id="quiz-submit">Submit</button></div>`;
  }
  el.innerHTML =
    `<div class="muted">${quizIndex + 1} / ${quizQueue.length} &middot; score ${quizScore}</div>` +
    `<div class="card"><div class="quiz-prompt">${escapeHtml(q.prompt)}</div>${body}` +
    `<div class="quiz-footer"><span id="quiz-feedback"></span>` +
    `<button class="secondary" id="quiz-next" style="display:none">Next</button></div></div>`;

  if (q.type === "mc") {
    el.querySelectorAll(".quiz-options button").forEach((btn) => {
      btn.addEventListener("click", () => answerQuiz(q, btn.dataset.opt, btn));
    });
  } else {
    document.getElementById("quiz-submit").addEventListener("click", () => {
      answerQuiz(q, document.getElementById("quiz-text-input").value.trim());
    });
    document.getElementById("quiz-text-input").addEventListener("keydown", (e) => {
      if (e.key === "Enter") answerQuiz(q, e.target.value.trim());
    });
  }
  document.getElementById("quiz-next").addEventListener("click", () => {
    quizIndex += 1;
    renderQuizQuestion();
  });
}

function answerQuiz(q, given, btnEl) {
  if (quizAnswered) return;
  quizAnswered = true;
  const correct = given === q.answer;
  if (correct) quizScore += 1;

  if (q.type === "mc") {
    document.querySelectorAll(".quiz-options button").forEach((btn) => {
      btn.disabled = true;
      if (btn.dataset.opt === q.answer) btn.classList.add("correct");
      else if (btn === btnEl) btn.classList.add("wrong");
    });
  } else {
    document.getElementById("quiz-text-input").disabled = true;
    document.getElementById("quiz-submit").disabled = true;
  }
  document.getElementById("quiz-feedback").textContent = correct
    ? "Correct"
    : `Answer: ${q.answer}`;
  document.getElementById("quiz-next").style.display = "inline-block";

  run(
    "INSERT INTO quiz_log (exercise_id, grammar_point_id, correct, answered_at) VALUES (?,?,?,?)",
    [q.id, q.grammar_point_id, correct ? 1 : 0, new Date().toISOString()]
  );
  persist();
}

// ---------- Progress ----------

function renderProgress() {
  const today = todayISO();
  const totals = queryAll(
    `SELECT
       (SELECT COUNT(*) FROM grammar_points WHERE pattern IS NOT NULL) AS drillable,
       (SELECT COUNT(*) FROM grammar_points gp LEFT JOIN srs_state s ON s.grammar_point_id = gp.id
          WHERE gp.pattern IS NOT NULL AND (s.due_date IS NULL OR s.due_date <= ?)) AS due,
       (SELECT COUNT(*) FROM quiz_log) AS attempts,
       (SELECT COUNT(*) FROM quiz_log WHERE correct = 1) AS correct`,
    [today]
  )[0];

  const perChapter = queryAll(
    `SELECT c.number, c.title,
       (SELECT COUNT(*) FROM grammar_points gp WHERE gp.chapter_id = c.id AND gp.pattern IS NOT NULL) AS drillable,
       (SELECT COUNT(*) FROM grammar_points gp LEFT JOIN srs_state s ON s.grammar_point_id = gp.id
          WHERE gp.chapter_id = c.id AND gp.pattern IS NOT NULL AND (s.due_date IS NULL OR s.due_date <= ?)) AS due,
       (SELECT COUNT(*) FROM quiz_log ql JOIN grammar_points gp ON gp.id = ql.grammar_point_id WHERE gp.chapter_id = c.id) AS attempts,
       (SELECT COUNT(*) FROM quiz_log ql JOIN grammar_points gp ON gp.id = ql.grammar_point_id WHERE gp.chapter_id = c.id AND ql.correct = 1) AS correct
     FROM chapters c ORDER BY c.number`,
    [today]
  );

  const accuracy = totals.attempts ? Math.round((100 * totals.correct) / totals.attempts) : null;

  const el = document.getElementById("progress-content");
  el.innerHTML =
    `<div class="card">` +
    `<table class="stats">` +
    `<tr><th>Drillable points</th><td>${totals.drillable}</td></tr>` +
    `<tr><th>Due now</th><td>${totals.due}</td></tr>` +
    `<tr><th>Quiz attempts</th><td>${totals.attempts}</td></tr>` +
    `<tr><th>Quiz accuracy</th><td>${accuracy === null ? "—" : accuracy + "%"}</td></tr>` +
    `</table></div>` +
    `<div class="card"><table class="stats"><tr><th>Chapter</th><th>Drillable</th><th>Due</th><th>Attempts</th><th>Accuracy</th></tr>` +
    perChapter
      .map((c) => {
        const acc = c.attempts ? Math.round((100 * c.correct) / c.attempts) : null;
        return `<tr><td>${c.number}. ${escapeHtml(c.title)}</td><td>${c.drillable}</td><td>${c.due}</td><td>${c.attempts}</td><td>${acc === null ? "—" : acc + "%"}</td></tr>`;
      })
      .join("") +
    `</table></div>` +
    `<div class="actions-row"><button class="secondary" id="reset-progress">Reset all progress</button></div>`;

  document.getElementById("reset-progress").addEventListener("click", async () => {
    if (!confirm("Delete all SRS and quiz progress? This cannot be undone.")) return;
    run("DELETE FROM srs_state");
    run("DELETE FROM quiz_log");
    await persist();
    renderProgress();
  });
}

// ---------- misc ----------

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function setupNav() {
  document.querySelectorAll("#main-nav button").forEach((btn) => {
    btn.addEventListener("click", () => showView(btn.dataset.view));
  });
}

function setupExportImport() {
  document.getElementById("btn-export").addEventListener("click", () => {
    const blob = new Blob([db.export()], { type: "application/octet-stream" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `jgrammar-progress-${todayISO()}.db`;
    a.click();
    URL.revokeObjectURL(a.href);
  });
  const fileInput = document.getElementById("file-import");
  document.getElementById("btn-import").addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", async () => {
    const file = fileInput.files[0];
    if (!file) return;
    if (!confirm("Import will replace current progress with the contents of this file. Continue?")) {
      fileInput.value = "";
      return;
    }
    const buf = await file.arrayBuffer();
    const SQL = await initSqlJs({ locateFile: (f) => "vendor/" + f });
    db = new SQL.Database(new Uint8Array(buf));
    await persist();
    fileInput.value = "";
    showView(currentView);
  });
}

async function main() {
  await initDb();
  document.getElementById("loading").style.display = "none";
  setupNav();
  setupExportImport();
  const initial = { view: "browse", screen: "chapters" };
  history.replaceState(initial, "");
  applyState(initial);
}

main();
