-- StayDesk has grown: 100 hotels, 200,000 bookings.
DROP TABLE IF EXISTS bookings, guests, room_types, hotels;
CREATE TABLE hotels (
  id   INTEGER PRIMARY KEY,
  name TEXT NOT NULL
);
CREATE TABLE room_types (
  id    INTEGER PRIMARY KEY,
  hotel INTEGER NOT NULL REFERENCES hotels (id),
  name  TEXT NOT NULL
);
CREATE TABLE guests (
  id    INTEGER PRIMARY KEY,
  name  TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE
);
CREATE TABLE bookings (
  id        INTEGER PRIMARY KEY,
  guest     INTEGER NOT NULL REFERENCES guests (id),
  room_type INTEGER NOT NULL REFERENCES room_types (id),
  arrive    DATE NOT NULL,
  leave     DATE NOT NULL,
  total     INTEGER NOT NULL
);

INSERT INTO hotels
  SELECT n, 'Hotel ' || n FROM generate_series(1, 100) n;
INSERT INTO room_types
  SELECT n, 1 + n % 100, 'Double ' || n
  FROM generate_series(1, 300) n;
INSERT INTO guests
  SELECT n, 'Guest ' || n, 'guest' || n || '@example.com'
  FROM generate_series(1, 50000) n;
UPDATE guests SET name = 'Asha', email = 'asha@example.com'
  WHERE id = 777;

SELECT setseed(0.7);                 -- the same dates each time
INSERT INTO bookings
  SELECT n, 1 + n % 50000, 1 + n % 300, day, day + 2, 1300000
  FROM (SELECT n, DATE '2024-01-01'
               + (random() * 1100)::int AS day
        FROM generate_series(1, 200000) n) AS made_up;
UPDATE bookings SET arrive = '2027-01-08', leave = '2027-01-10'
  WHERE id = 776;                    -- Asha's next stay
ANALYZE;                             -- count, for the planner
