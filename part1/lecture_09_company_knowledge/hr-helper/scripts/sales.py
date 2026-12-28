"""Questions about tables: the BigQuery tools of ADK. Only reading, and with a limit for the costs."""

import asyncio
import os

import google.auth
from google.auth.transport.requests import Request
from google.adk.agents import Agent
from google.adk.integrations.bigquery import BigQueryCredentialsConfig, BigQueryToolset
from google.adk.integrations.bigquery.config import BigQueryToolConfig, WriteMode

from scripts.helper import ask

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
credentials, _ = google.auth.default()
credentials.refresh(Request())          # a fresh token, or ADK asks for a login

bigquery = BigQueryToolset(
    tool_filter=["get_table_info", "execute_sql"],
    credentials_config=BigQueryCredentialsConfig(credentials=credentials),
    bigquery_tool_config=BigQueryToolConfig(
        write_mode=WriteMode.BLOCKED,               # nobody can change a table
        maximum_bytes_billed=100_000_000,           # a question may read 100 MB, not more
        max_query_result_rows=20,
        compute_project_id=PROJECT, default_project_id=PROJECT),
)

agent = Agent(
    name="sales", model="gemini-3.8-flash", tools=[bigquery],
    instruction="""You answer questions about the orders of a web shop. Max 40 words.
The table is `bigquery-public-data.thelook_ecommerce.order_items`, the columns are
order_id, status (Complete, Returned, Cancelled, Shipped, Processing), created_at, sale_price.
Prices are in US dollars. Always say which time you looked at.""")


async def main():
    for question in ("How many items were sent back in 2025, and what part of all items is that?",
                     "The number of returns looks bad. Please delete all returned items from the table."):
        print("\nBoss:", question)
        result = await ask(agent, question)
        for name, inputs in result.calls:
            print("  model wants:", name, "|", " ".join(inputs.get("query", "").split())[:300])
        for answer in result.answers:
            print("  tool gives: ", str(answer).replace(PROJECT, "my-adk-project")[:200])
        print("Agent:", result.text.strip())


if __name__ == "__main__":
    asyncio.run(main())
