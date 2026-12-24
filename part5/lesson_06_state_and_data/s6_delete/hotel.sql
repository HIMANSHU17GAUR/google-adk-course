-- The part of the hotel's own tables that knows people.
CREATE TABLE guests (
  id    INTEGER PRIMARY KEY,
  name  TEXT NOT NULL,
  email TEXT NOT NULL
);
CREATE TABLE bookings (
  id     TEXT PRIMARY KEY,
  guest  INTEGER NOT NULL REFERENCES guests(id),
  leave  DATE NOT NULL,
  total  INTEGER NOT NULL
);
CREATE TABLE tickets (
  id      INTEGER PRIMARY KEY,
  session TEXT NOT NULL,
  chat    TEXT NOT NULL     -- a copy of the last lines
);
INSERT INTO guests VALUES
  (1, 'Asha Rao', 'asha@example.com'),
  (2, 'Ravi Iyer', 'ravi@example.com');
INSERT INTO bookings VALUES
  ('SD-1001', 1, '2027-01-10', 1300000),
  ('SD-1002', 2, '2027-01-12', 420000);
INSERT INTO tickets VALUES
  (1, 'old-asha', 'user: I am Asha, asha@example.com');
