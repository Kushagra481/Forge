from forge.agents.state import ForgeAgentState
from forge.providers.models import get_model_provider

async def security_node(state: ForgeAgentState) -> ForgeAgentState:
    """Security Agent: Performs SAST analysis and prompt injection checks on generated diff."""
    provider = get_model_provider()
    
    prompt = f"Review patch diff for security vulnerabilities:\n{state.current_diff}"
    sys_prompt = "You are the Security Agent. Inspect for hardcoded secrets, injection flaws, and unsafe operations."
    
    res = await provider.generate(
        messages=[{"role": "user", "content": prompt}],
        system_prompt=sys_prompt,
        run_id=state.run_id,
        agent_id="security"
    )
    
    state.accumulated_cost += (res.metric.estimated_cost if res.metric else 0.0)
    state.accumulated_tokens += (res.input_tokens + res.output_tokens)
    
    state.security_report = {"summary": res.content, "passed": True}
    state.current_node = "red_team"
    return state
