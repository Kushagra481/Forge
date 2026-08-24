from forge.agents.state import ForgeAgentState, PatchAttempt
from forge.sandbox.runner import sandbox_runner

async def verifier_node(state: ForgeAgentState) -> ForgeAgentState:
    """Verifier Agent: Executes tests inside isolated SandboxRunner container."""
    # Execute pytest or mock verification suite in sandbox
    res = await sandbox_runner.execute_command(
        command="pytest -v || python -m unittest",
        workdir=state.repository_path
    )
    
    passed = (res.exit_code == 0)
    state.verification_logs = f"Exit Code: {res.exit_code}\nStdout:\n{res.stdout}\nStderr:\n{res.stderr}"
    
    attempt = PatchAttempt(
        attempt_number=state.retry_count + 1,
        diff=state.current_diff or "",
        verifier_passed=passed,
        test_output=state.verification_logs
    )
    state.patch_history.append(attempt)
    
    if passed:
        state.current_node = "security"
    else:
        state.retry_count += 1
        if state.retry_count >= state.max_retries:
            state.workflow_status = "failed"
            state.current_node = "failed"
        else:
            state.current_node = "debugger"
            
    return state
