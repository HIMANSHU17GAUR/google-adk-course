CREATE TABLE hotels (
  id   TEXT PRIMARY KEY,           -- seaview
  name TEXT NOT NULL,
  city TEXT NOT NULL,
  zone TEXT NOT NULL               -- Asia/Kolkata
);
CREATE TABLE room_types (
  id     TEXT PRIMARY KEY,         -- seaview-double
  hotel  TEXT NOT NULL REFERENCES hotels(id),
  name   TEXT NOT NULL,
  sleeps INTEGER NOT NULL CHECK (sleeps > 0),
  price  INTEGER NOT NULL CHECK (price > 0)  -- paise a night
);
CREATE TABLE stock (
  room_type TEXT NOT NULL REFERENCES room_types(id),
  night     TEXT NOT NULL,         -- 2027-01-08
  free      INTEGER NOT NULL CHECK (free >= 0),
  PRIMARY KEY (room_type, night)
);
CREATE TABLE guests (
  id    INTEGER PRIMARY KEY,
  name  TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE
);
CREATE TABLE bookings (
  id        TEXT PRIMARY KEY,      -- SD-1001
  request   TEXT NOT NULL UNIQUE,  -- stops a second copy
  guest     INTEGER NOT NULL REFERENCES guests(id),
  room_type TEXT NOT NULL REFERENCES room_types(id),
  arrive    TEXT NOT NULL,
  leave     TEXT NOT NULL,
  total     INTEGER NOT NULL,      -- the price we promised
  status    TEXT NOT NULL
            CHECK (status IN ('booked', 'cancelled')),
  CHECK (leave > arrive)
);
CREATE TABLE tickets (
  id      INTEGER PRIMARY KEY,
  session TEXT NOT NULL,           -- the chat of this guest
  reason  TEXT NOT NULL,
  wish    TEXT NOT NULL,           -- one line, by the model
  chat    TEXT NOT NULL,           -- the last lines, by code
  opened  TEXT NOT NULL,
  closed  TEXT                     -- empty: still open
);
CREATE UNIQUE INDEX one_open_ticket
  ON tickets (session) WHERE closed IS NULL;
CREATE TABLE switch (              -- the kill switch, one row
  is_off INTEGER NOT NULL CHECK (is_off IN (0, 1))
);
INSERT INTO switch VALUES (0);
