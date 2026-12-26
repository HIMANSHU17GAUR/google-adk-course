"""The old agent of the shipping team, written with LangChain."""

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

PARCELS = {'BB-1001': 'in the delivery van', 'BB-1002': 'waiting at customs'}


@tool
def track_parcel(number: str) -> str:
    """Returns where a parcel is. The number looks like BB-1001."""
    return PARCELS.get(number, 'unknown parcel number')


agent = create_agent(
    model=ChatGoogleGenerativeAI(model='gemini-3.8-flash', vertexai=True),
    tools=[track_parcel],
    system_prompt='You help customers with their parcel. Answer in one sentence.',
)

if __name__ == '__main__':
    question = 'Where is my parcel BB-1002?'
    result = agent.invoke({'messages': [{'role': 'user', 'content': question}]})
    print(result['messages'][-1].text)
