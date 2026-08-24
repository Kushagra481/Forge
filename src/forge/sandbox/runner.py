import os
import sys
import time
import shutil
import asyncio
import tempfile
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

from forge.sandbox.policies import SandboxPolicy, default_sandbox_policy

class ExecutionResult(BaseModel):
    exit_code: int
    stdout: str
    stderr: str
    duration_seconds: float
    sandbox_backend: str # "docker" or "subprocess_fallback"
    timed_out: bool = False

class SandboxRunner:
    def __init__(self, policy: SandboxPolicy = default_sandbox_policy):
        self.policy = policy
        self._docker_available: Optional[bool] = None

    def _check_docker(self) -> bool:
        if self._docker_available is not None:
            return self._docker_available
        try:
            res = subprocess.run(["docker", "--version"], capture_output=True, text=True, timeout=3)
            self._docker_available = (res.returncode == 0)
        except Exception:
            self._docker_available = False
        return self._docker_available

    async def execute_command(
        self,
        command: str,
        workdir: str,
        env_vars: Optional[Dict[str, str]] = None
    ) -> ExecutionResult:
        """Runs command in isolated environment (Docker container or restricted subprocess fallback)."""
        start_time = time.time()
        sanitize_env = {}
        if env_vars:
            for k, v in env_vars.items():
                if not any(pattern in k.upper() for pattern in self.policy.forbidden_env_patterns):
                    sanitize_env[k] = v

        if self._check_docker():
            return await self._run_docker(command, workdir, sanitize_env, start_time)
        else:
            return await self._run_subprocess(command, workdir, sanitize_env, start_time)

    async def _run_subprocess(
        self,
        command: str,
        workdir: str,
        env_vars: Dict[str, str],
        start_time: float
    ) -> ExecutionResult:
        current_env = dict(os.environ)
        # Scrub secrets from environment
        for k in list(current_env.keys()):
            if any(p in k.upper() for p in self.policy.forbidden_env_patterns):
                del current_env[k]
        current_env.update(env_vars)

        timed_out = False
        try:
            process = await asyncio.create_subprocess_shell(
                command,
                cwd=workdir,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=current_env
            )
            try:
                stdout_bytes, stderr_bytes = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.policy.timeout_seconds
                )
                exit_code = process.returncode or 0
                stdout = stdout_bytes.decode(errors="replace")
                stderr = stderr_bytes.decode(errors="replace")
            except asyncio.TimeoutError:
                process.kill()
                stdout = ""
                stderr = f"Execution timed out after {self.policy.timeout_seconds} seconds."
                exit_code = -1
                timed_out = True
        except Exception as e:
            stdout = ""
            stderr = f"Subprocess launch failed: {str(e)}"
            exit_code = -1

        duration = round(time.time() - start_time, 3)
        return ExecutionResult(
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            duration_seconds=duration,
            sandbox_backend="subprocess_fallback",
            timed_out=timed_out
        )

    async def _run_docker(
        self,
        command: str,
        workdir: str,
        env_vars: Dict[str, str],
        start_time: float
    ) -> ExecutionResult:
        docker_cmd = [
            "docker", "run", "--rm",
            f"--memory={self.policy.memory_limit_mb}m",
            f"--cpus={self.policy.max_cpu_cores}",
            "-v", f"{os.path.abspath(workdir)}:/workspace",
            "-w", "/workspace"
        ]
        if not self.policy.allow_network_access:
            docker_cmd.append("--network=none")
        for k, v in env_vars.items():
            docker_cmd.extend(["-e", f"{k}={v}"])

        docker_cmd.extend(["python:3.11-slim", "bash", "-c", command])

        timed_out = False
        try:
            process = await asyncio.create_subprocess_exec(
                *docker_cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            try:
                stdout_bytes, stderr_bytes = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.policy.timeout_seconds
                )
                exit_code = process.returncode or 0
                stdout = stdout_bytes.decode(errors="replace")
                stderr = stderr_bytes.decode(errors="replace")
            except asyncio.TimeoutError:
                process.kill()
                stdout = ""
                stderr = f"Docker execution timed out after {self.policy.timeout_seconds} seconds."
                exit_code = -1
                timed_out = True
        except Exception as e:
            stdout = ""
            stderr = f"Docker container launch error: {str(e)}"
            exit_code = -1

        duration = round(time.time() - start_time, 3)
        return ExecutionResult(
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            duration_seconds=duration,
            sandbox_backend="docker",
            timed_out=timed_out
        )

sandbox_runner = SandboxRunner()
