"""Which names are allowed?"""

from google.adk.agents import Agent

for name in ["invoice_agent", "invoice agent", "invoice-agent", "2nd_agent", "user"]:
    try:
        Agent(name=name)
        print("okay   ", name)
    except ValueError as error:
        reason = str(error).split("Value error, ")[-1].split(" [type")[0]
        print("not ok ", name, "->", reason[:100])
