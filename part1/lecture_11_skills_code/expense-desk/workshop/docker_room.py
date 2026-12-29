"""Our own room for an agent: a small Linux computer in a box, without internet and with little memory."""

import io
import tarfile
from pathlib import Path

import docker
from google.adk.environment import BaseEnvironment
from google.adk.environment._base_environment import ExecutionResult


class DockerRoom(BaseEnvironment):
    def __init__(self, files: list[Path]):
        self.files, self.box = files, None

    @property
    def working_dir(self) -> Path:
        return Path("/work")

    async def initialize(self, *, ctx=None):
        if self.box is None:
            self.box = docker.from_env().containers.run(
                "python:3.12-slim", "sleep infinity", detach=True, auto_remove=True, working_dir="/work",
                network_mode="none", mem_limit="256m", pids_limit=64)
            for file in self.files:
                await self.write_file(file.name, file.read_bytes())
        self.is_initialized = True

    async def execute(self, command: str, *, timeout=None, ctx=None) -> ExecutionResult:
        limit = int(min(timeout or 30, 30))
        code, (out, err) = self.box.exec_run(["timeout", str(limit), "sh", "-c", command], demux=True)
        return ExecutionResult(exit_code=code, stdout=(out or b"").decode(), stderr=(err or b"").decode(),
                               timed_out=code == 124)

    async def read_file(self, path, *, ctx=None) -> bytes:
        code, out = self.box.exec_run(["cat", str(path)])
        if code:
            raise FileNotFoundError(path)
        return out

    async def write_file(self, path, content, *, ctx=None):
        content = content.encode() if isinstance(content, str) else content
        packet, info = io.BytesIO(), tarfile.TarInfo(str(Path("/work") / path).lstrip("/"))
        info.size = len(content)
        with tarfile.open(fileobj=packet, mode="w") as tar:
            tar.addfile(info, io.BytesIO(content))
        self.box.put_archive("/", packet.getvalue())

    async def close(self):
        if self.box is not None:
            self.box.kill()
            self.box = None
