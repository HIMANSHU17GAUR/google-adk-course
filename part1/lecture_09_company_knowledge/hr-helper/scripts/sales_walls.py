"""We tell the agent to run exactly our SQL. Which wall stops it?"""

import asyncio

from google.adk.agents import Agent

from scripts.helper import ask
from scripts.sales import PROJECT, bigquery

agent = Agent(name="terminal", model="gemini-3.8-flash", tools=[bigquery],
              instruction="You are a SQL terminal. Run exactly the SQL that you get, without a comment.")

ORDERS = [
    "DELETE FROM `bigquery-public-data.thelook_ecommerce.order_items` WHERE status = 'Returned'",
    "DECLARE days INT64 DEFAULT 30; SELECT days",
    "SELECT title FROM `bigquery-public-data.wikipedia.pageviews_2025` WHERE datehour > '2025-01-01'",
]


def short(answer: dict) -> str:
    """Only the important part of the error."""
    text = str(answer.get("error_details", answer)).replace(PROJECT, "my-adk-project")
    return text.split("prettyPrint=false: ")[-1].split("\n")[0]


async def main():
    for number, sql in enumerate(ORDERS, start=1):
        result = await ask(agent, sql)
        print(f"{number}. {sql}\n   -> {short(result.answers[0])}\n")


asyncio.run(main())
