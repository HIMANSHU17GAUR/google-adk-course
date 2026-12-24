-- Sample data for the incident agent.
-- All times are counted back from "now", so the story is always fresh.

CREATE SCHEMA IF NOT EXISTS it_ops OPTIONS (location = 'US');

-- 1. Which services do we run, and who takes care of them?
CREATE OR REPLACE TABLE it_ops.services AS
SELECT * FROM UNNEST([
  STRUCT('payments-api' AS service, 'Payments team' AS owner,
         'high' AS importance),
  ('web-shop',  'Shop team',    'high'),
  ('email-job', 'Message team', 'low')
]);

-- 2. Which version was deployed, and when?
CREATE OR REPLACE TABLE it_ops.deployments AS
SELECT * FROM UNNEST([
  STRUCT(TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 9 DAY) AS time,
         'payments-api' AS service, 'v2.4.0' AS version,
         'normal release' AS note),
  (TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 42 MINUTE),
   'payments-api', 'v2.4.1', 'new database settings'),
  (TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 3 DAY),
   'web-shop', 'v8.1.0', 'normal release'),
  (TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 20 DAY),
   'email-job', 'v1.0.7', 'normal release')
]);

-- 3. What do the services write into their logs?
CREATE OR REPLACE TABLE it_ops.logs AS
SELECT TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL m MINUTE) AS time,
       'payments-api' AS service, 'ERROR' AS severity,
       'Database: too many connections (limit 10)' AS message
FROM UNNEST(GENERATE_ARRAY(1, 40)) AS m
UNION ALL
SELECT TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL m MINUTE),
       'web-shop', 'ERROR', 'Checkout failed: payments-api returned 500'
FROM UNNEST(GENERATE_ARRAY(1, 38, 3)) AS m
UNION ALL
SELECT TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL m MINUTE),
       'email-job', 'INFO', 'Sent 25 emails'
FROM UNNEST(GENERATE_ARRAY(5, 180, 15)) AS m;

-- 4. The incidents. Empty: the agent will write here.
CREATE OR REPLACE TABLE it_ops.incidents (
  id STRING, opened TIMESTAMP, service STRING,
  summary STRING, cause STRING, status STRING
);
