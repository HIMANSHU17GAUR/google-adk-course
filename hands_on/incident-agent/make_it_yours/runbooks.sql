-- Your own knowledge: what must a person know before a change?
CREATE OR REPLACE TABLE it_ops.runbooks AS
SELECT * FROM UNNEST([
  STRUCT('payments-api' AS service,
         'Before a rollback, call the finance team on extension 4410. '
         || 'They must stop the evening payout first.' AS rule),
  ('web-shop', 'Show the maintenance page before you restart it.')
]);
