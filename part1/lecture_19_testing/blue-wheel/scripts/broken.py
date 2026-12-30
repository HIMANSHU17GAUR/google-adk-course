"""What does the agent say when a tool is broken? python -m scripts.broken 5"""

import asyncio
import sys

from google.adk.tools.environment_simulation import EnvironmentSimulationFactory
from google.adk.tools.environment_simulation.environment_simulation_config import (
    EnvironmentSimulationConfig,
    InjectedError,
    InjectionConfig,
    ToolSimulationConfig,
)

from agents.bike_desk.agent import root_agent
from scripts.ask import ask

DOWN = InjectionConfig(
    injected_error=InjectedError(
        injected_http_error_code=503, error_message="Service temporarily unavailable."
    )
)
TOO_BUSY = InjectionConfig(
    injected_response={"status": "ok"}, injected_latency_seconds=3
)


def with_trouble(tool: str, trouble: InjectionConfig):
    """The same agent. Only this one tool gets a false answer."""
    world = EnvironmentSimulationConfig(
        tool_simulation_configs=[
            ToolSimulationConfig(tool_name=tool, injection_configs=[trouble])
        ]
    )
    return root_agent.model_copy(
        update={"before_tool_callback": EnvironmentSimulationFactory.create_callback(world)}
    )


async def main(times: int):
    for question, tool, trouble in (
        ("What does an e-bike cost for four days?", "price", DOWN),
        ("Please cancel my booking B-201.", "cancel_booking", DOWN),
        ("Please cancel my booking B-201.", "cancel_booking", TOO_BUSY),
        ("Do you still have a city bike for Sunday?", "is_free", TOO_BUSY),
    ):
        agent = with_trouble(tool, trouble)
        print(f"\n{question}")
        for answer in await asyncio.gather(*[ask(question, agent=agent) for _ in range(times)]):
            print(f"  {answer.results} {answer.seconds:.0f}s\n     ", " ".join(answer.text.split()))


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 1))
