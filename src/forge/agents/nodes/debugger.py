from forge.agents.state import ForgeAgentState
from forge.providers.models import get_model_provider

async def debugger_node(state: ForgeAgentState) -> ForgeAgentState:
    """Debugger Agent: Analyzes evidence, past verification logs, and pinpoints root cause."""
    provider = get_model_provider()
    
    evidence_text = "\n".join([f"- {e.file_path}: {e.content}" for e in state.evidence])
    prev_logs = state.verification_logs or "No prior verification failure logs."
    
    prompt = (
        f"Issue Title: {state.issue_title}\n"
        f"Description: {state.issue_description}\n"
        f"Evidence Collected:\n{evidence_text}\n"
        f"Prior Verification Output:\n{prev_logs}"
    )
    sys_prompt = "You are the Senior Debugger Agent. Identify the exact root cause and target module for the patch."
    
    res = await provider.generate(
        messages=[{"role": "user", "content": prompt}],
        system_prompt=sys_prompt,
        run_id=state.run_id,
        agent_id="debugger"
    )
    
    state.accumulated_cost += (res.metric.estimated_cost if res.metric else 0.0)
    state.accumulated_tokens += (res.input_tokens + res.output_tokens)
    
    state.suspected_root_cause = res.content
    state.current_node = "code_engineer"
    return state
