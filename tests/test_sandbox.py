import pytest
from forge.sandbox.runner import SandboxRunner
from forge.sandbox.policies import SandboxPolicy

@pytest.mark.asyncio
async def test_sandbox_execution_success(tmp_path):
    runner = SandboxRunner()
    res = await runner.execute_command(
        command="python -c \"print('FORGE_SANDBOX_OK')\"",
        workdir=str(tmp_path)
    )
    assert res.exit_code == 0
    assert "FORGE_SANDBOX_OK" in res.stdout
    assert res.timed_out is False
    assert res.sandbox_backend in ["docker", "subprocess_fallback"]

@pytest.mark.asyncio
async def test_sandbox_timeout(tmp_path):
    policy = SandboxPolicy(timeout_seconds=1)
    runner = SandboxRunner(policy=policy)
    res = await runner.execute_command(
        command="python -c \"import time; time.sleep(5)\"",
        workdir=str(tmp_path)
    )
    assert res.exit_code != 0
    assert res.timed_out is True
