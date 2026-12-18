"""Questions the support team asks, answered with SQL.

    python analytics.py
"""
import os

from google.cloud import bigquery

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
DATASET = os.environ.get("ANALYTICS_DATASET",
                         "support_analytics")
EVENTS = f"`{PROJECT}.{DATASET}.agent_events`"
client = bigquery.Client(project=PROJECT)

ANSWER_TIME = f"""
SELECT COUNT(*) AS conversations,
  APPROX_QUANTILES(ms, 100)[OFFSET(50)] AS p50_ms,
  APPROX_QUANTILES(ms, 100)[OFFSET(95)] AS p95_ms
FROM (SELECT INT64(latency_ms.total_ms) AS ms FROM {EVENTS}
      WHERE event_type = 'INVOCATION_COMPLETED')"""

TOOLS = f"""
SELECT STRING(content.tool) AS tool, COUNT(*) AS calls,
  COUNTIF(content.result.error IS NOT NULL) AS refused,
  ROUND(AVG(INT64(latency_ms.total_ms)), 1) AS avg_ms
FROM {EVENTS} WHERE event_type = 'TOOL_COMPLETED'
GROUP BY tool ORDER BY calls DESC"""

TOKENS = f"""
SELECT ROUND(AVG(tokens)) AS average, MAX(tokens) AS most
FROM (SELECT invocation_id,
        SUM(INT64(content.usage.total)) AS tokens
      FROM {EVENTS} WHERE event_type = 'LLM_RESPONSE'
      GROUP BY invocation_id)"""

REFUSED_QUESTIONS = f"""
SELECT STRING(q.content.text_summary) AS question,
  STRING(t.content.tool) AS tool, COUNT(*) AS times
FROM {EVENTS} t JOIN {EVENTS} q USING (invocation_id)
WHERE t.event_type = 'TOOL_COMPLETED'
  AND t.content.result.error IS NOT NULL
  AND q.event_type = 'USER_MESSAGE_RECEIVED'
GROUP BY question, tool ORDER BY times DESC"""


def show(title, sql):
    rows = list(client.query(sql).result())
    print(f"\n{title}")
    if not rows:
        print("  (no rows)")
        return
    names = list(rows[0].keys())
    width = [max(len(n), *(len(str(r[n])) for r in rows))
             for n in names]
    print("  " + "  ".join(n.ljust(w)
                           for n, w in zip(names, width)))
    for r in rows:
        print("  " + "  ".join(str(r[n]).ljust(w)
                               for n, w in zip(names, width)))


show("Answer time", ANSWER_TIME)
show("Tools", TOOLS)
show("Tokens per conversation", TOKENS)
show("Questions that led to a refusal", REFUSED_QUESTIONS)
