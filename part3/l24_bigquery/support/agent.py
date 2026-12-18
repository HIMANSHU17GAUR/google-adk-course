"""Support agent that streams its events to BigQuery."""
import os

from google.adk import Agent
from google.adk.apps import App
from google.adk.plugins import (
    bigquery_agent_analytics_plugin as bq)

from .guards import guard_refund
from .privacy import for_analytics
from .store import (get_order, help_article, refund,
                    track_parcel)

MODEL = "gemini-3.5-flash"

INSTRUCTION = """\
You are the support assistant of an online store.
- Look up the order with get_order before you answer about it.
- For "where is my order" questions, also call track_parcel.
- Refund only delivered orders, up to the order amount.
  Above Rs 2000, do not call refund: say a person will
  review it within one working day.
- For policy questions, call help_article and answer only
  from the article.
- Never invent order details, dates or policies.
Answer in two or three short sentences."""

root_agent = Agent(
    name="support",
    model=MODEL,
    instruction=INSTRUCTION,
    tools=[get_order, track_parcel, refund, help_article],
    before_tool_callback=guard_refund,
)

analytics = bq.BigQueryAgentAnalyticsPlugin(
    project_id=os.environ["GOOGLE_CLOUD_PROJECT"],
    dataset_id=os.environ.get("ANALYTICS_DATASET",
                              "support_analytics"),
    location="US",
    config=bq.BigQueryLoggerConfig(
        table_id="agent_events",
        content_formatter=for_analytics,
        max_content_length=2000,
        custom_tags={"app_version": "1.0"},
    ),
)

app = App(name="support", root_agent=root_agent,
          plugins=[analytics])
