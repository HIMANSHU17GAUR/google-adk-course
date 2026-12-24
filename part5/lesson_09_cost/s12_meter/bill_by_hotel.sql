-- The cost of each hotel, from the billing export in BigQuery.
-- From https://docs.cloud.google.com/billing/docs/how-to/bq-examples
-- ("Group by label value for a specific key"). We changed only
-- the names. We did not run it. Put in the name of your own table:
-- it ends with the ID of your billing account.
SELECT
  labels.value AS hotel,
  SUM(cost) AS cost
FROM `my-project.billing.gcp_billing_export_v1_XXXXXX`
LEFT JOIN UNNEST(labels) AS labels
  ON labels.key = "hotel"
GROUP BY hotel;
