"""One small helper: every question to BigQuery goes through here."""

import os

from google.cloud import bigquery

DATASET = os.environ.get("INCIDENT_DATASET", "it_ops")


def ask(sql: str, **values) -> list[dict]:
    """Runs one SQL text. The values travel apart from the text."""
    client = bigquery.Client()
    job = client.query(
        sql.replace("it_ops.", f"{DATASET}."),
        job_config=bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter(
                    name,
                    "INT64" if isinstance(value, int) else "STRING",
                    value,
                )
                for name, value in values.items()
            ]
        ),
    )
    return [
        {
            key: value.strftime("%Y-%m-%d %H:%M UTC")
            if hasattr(value, "strftime")
            else value
            for key, value in row.items()
        }
        for row in job.result()
    ]
