"""The gate of the company, and its guard. In real life: a proxy that your network team runs.
python -m scripts.gate            writes down who wants to go where
python -m scripts.gate list.txt   only opens for the addresses in the list"""

import asyncio
import sys
from pathlib import Path

ALLOWED = Path(sys.argv[1]).read_text().split() if len(sys.argv) > 1 else None
seen = {}


async def copy(a, b):
    try:
        while data := await a.read(65536):
            b.write(data)
            await b.drain()
    except OSError:
        pass
    b.close()


async def visitor(reader, writer):
    line = (await reader.readline()).decode()  # CONNECT aiplatform.googleapis.com:443 HTTP/1.1
    while (await reader.readline()).strip():
        pass
    host, _, port = line.split()[1].rpartition(":")
    good = line.startswith("CONNECT") and (ALLOWED is None or host in ALLOWED)
    if host not in seen or not good:
        print("open  " if good else "CLOSED", host, flush=True)
    seen[host] = seen.get(host, 0) + 1
    if not good:
        writer.write(b"HTTP/1.1 403 Not on the list\r\n\r\n")
        return writer.close()
    out_reader, out_writer = await asyncio.open_connection(host, int(port))
    writer.write(b"HTTP/1.1 200 Go on\r\n\r\n")
    await asyncio.gather(copy(reader, out_writer), copy(out_reader, writer))


async def main():
    server = await asyncio.start_server(visitor, "0.0.0.0", 3128)
    print("the gate is ready, port 3128", flush=True)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
