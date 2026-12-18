"""Create or delete the BigQuery dataset for this lesson.

    python dataset.py create
    python dataset.py delete     # when you are done
"""
import os
import sys

from google.cloud import bigquery

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
DATASET = os.environ.get("ANALYTICS_DATASET",
                         "support_analytics")
client = bigquery.Client(project=PROJECT)
ref = f"{PROJECT}.{DATASET}"

if sys.argv[1:] == ["create"]:
    dataset = bigquery.Dataset(ref)
    dataset.location = "US"
    dataset.default_table_expiration_ms = 7 * 24 * 3600 * 1000
    client.create_dataset(dataset, exists_ok=True)
    print(f"dataset {DATASET} ready: US, 7 day table expiry")
elif sys.argv[1:] == ["delete"]:
    client.delete_dataset(ref, delete_contents=True,
                          not_found_ok=True)
    print(f"dataset {DATASET} deleted")
else:
    sys.exit(__doc__)
