-- One row for each hotel, and one row for each sale.
SET client_min_messages = warning;
DROP TABLE IF EXISTS today, sales;

CREATE TABLE today (hotel text PRIMARY KEY, sold int NOT NULL);
INSERT INTO today VALUES ('seaview', 0), ('garden', 0);

CREATE TABLE sales (
  id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  hotel text NOT NULL
);
