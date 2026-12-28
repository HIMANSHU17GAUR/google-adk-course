"""What does the booking system offer? And what does ADK make out of it?"""

import asyncio
import json

from hotel.tools import bookings


async def main():
    for tool in await bookings().get_tools():
        print(f"{tool.name:20} {tool.description[:60]}")
    tool = (await bookings(["find_bookings"]).get_tools())[0]
    print("\nwhat the model gets:", json.dumps(tool._get_declaration().model_dump(exclude_none=True, mode="json")))
    print("\nour own call:", await tool.run_async(args={"guest": "Ines"}, tool_context=None))


asyncio.run(main())
