-- The work queue of StayDesk: three small tables.
DROP TABLE IF EXISTS jobs, dead_jobs, letters;

CREATE TABLE jobs (
  id      int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  booking text NOT NULL,
  tries   int  NOT NULL DEFAULT 0,
  free_at timestamptz NOT NULL DEFAULT now(),
  error   text,
  done_at timestamptz
);

-- Jobs that failed three times. A person looks at them.
CREATE TABLE dead_jobs (
  id int PRIMARY KEY, booking text, tries int, error text
);

-- The result. One booking can have only one letter.
CREATE TABLE letters (
  booking text PRIMARY KEY, worker text
);
