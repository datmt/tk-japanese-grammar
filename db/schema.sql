-- Content tables (seeded once from PDFs, read-only at runtime)

CREATE TABLE chapters (
  id      INTEGER PRIMARY KEY,
  number  INTEGER NOT NULL,
  title   TEXT NOT NULL
);

CREATE TABLE grammar_points (
  id           INTEGER PRIMARY KEY,
  chapter_id   INTEGER NOT NULL REFERENCES chapters(id),
  section      TEXT NOT NULL,      -- "3.2.1"
  title        TEXT NOT NULL,
  pattern      TEXT,               -- e.g. "Noun/Na-Adj + だ"
  meaning      TEXT,
  formality    TEXT,               -- plain / polite / casual / written / etc
  prose        TEXT,               -- cleaned explanation text
  note         TEXT,               -- boxed "Note" callout, if any
  sort_order   INTEGER NOT NULL
);

CREATE TABLE vocabulary (
  id       INTEGER PRIMARY KEY,
  term     TEXT NOT NULL,
  reading  TEXT,
  meaning  TEXT,
  UNIQUE(term, reading)
);

CREATE TABLE grammar_point_vocab (
  grammar_point_id  INTEGER NOT NULL REFERENCES grammar_points(id),
  vocab_id          INTEGER NOT NULL REFERENCES vocabulary(id),
  note              TEXT,
  PRIMARY KEY (grammar_point_id, vocab_id)
);

CREATE TABLE examples (
  id                INTEGER PRIMARY KEY,
  grammar_point_id  INTEGER NOT NULL REFERENCES grammar_points(id),
  jp                TEXT NOT NULL,
  en                TEXT,
  sort_order        INTEGER NOT NULL
);

CREATE TABLE exercises (
  id                INTEGER PRIMARY KEY,
  grammar_point_id  INTEGER NOT NULL REFERENCES grammar_points(id),
  type              TEXT NOT NULL,   -- 'cloze' | 'mc' | 'translate'
  prompt            TEXT NOT NULL,
  answer            TEXT NOT NULL,
  options           TEXT             -- JSON array, only for 'mc'
);

-- User state tables (mutable, persisted via IndexedDB export/import in browser)

CREATE TABLE srs_state (
  grammar_point_id  INTEGER PRIMARY KEY REFERENCES grammar_points(id),
  ease              REAL NOT NULL DEFAULT 2.5,
  interval_days     REAL NOT NULL DEFAULT 0,
  due_date          TEXT,             -- ISO date
  reps              INTEGER NOT NULL DEFAULT 0,
  lapses            INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE quiz_log (
  id                INTEGER PRIMARY KEY,
  exercise_id       INTEGER NOT NULL REFERENCES exercises(id),
  grammar_point_id  INTEGER NOT NULL REFERENCES grammar_points(id),
  correct           INTEGER NOT NULL,  -- 0 or 1
  answered_at       TEXT NOT NULL      -- ISO datetime
);
