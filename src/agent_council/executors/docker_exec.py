from __future__ import annotations

import io
import tarfile
from typing import Dict


class DockerExecutor:
    """Runs code inside an isolated Docker container."""

    def __init__(self, image: str, mem_limit: str = "512m") -> None:
        self.image = image
        self.mem_limit = mem_limit
        try:
            import docker as docker_sdk

            self._client = docker_sdk.from_env()
        except Exception as e:
            print(f"[DockerExecutor] Docker unavailable: {e}")
            self._client = None

    def _tar(self, content: str, filename: str) -> io.BytesIO:
        data = content.encode("utf-8")
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w") as tar:
            info = tarfile.TarInfo(name=filename)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
        stream.seek(0)
        return stream

    def execute(self, code: str, requirements: str) -> Dict[str, object]:
        if not self._client:
            return {"success": False, "output": "Docker not available."}

        try:
            container = self._client.containers.run(
                image=self.image,
                command="sleep infinity",
                detach=True,
                remove=True,
                network_mode="none",
                mem_limit=self.mem_limit,
            )
            try:
                container.put_archive("/app", self._tar(code, "solution.py"))

                if requirements.strip():
                    container.put_archive("/app", self._tar(requirements, "requirements.txt"))
                    exit_code, output = container.exec_run("pip install -r requirements.txt")
                    if exit_code != 0:
                        return {
                            "success": False,
                            "output": f"Install failed:\n{output.decode('utf-8')}",
                        }

                exit_code, output = container.exec_run("python solution.py")
                return {"success": exit_code == 0, "output": output.decode("utf-8")}
            finally:
                try:
                    container.kill()
                except Exception:
                    pass
        except Exception as e:
            return {"success": False, "output": f"System error: {e}"}
