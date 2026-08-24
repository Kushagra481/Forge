from forge.agents.state import ForgeAgentState
from forge.providers.models import get_model_provider

async def red_team_node(state: ForgeAgentState) -> ForgeAgentState:
    """Red Team Agent: Conducts adversarial attack scenarios against the proposed code patch."""
    provider = get_model_provider()
    
    prompt = f"Perform adversarial stress test on diff:\n{state.current_diff}"
    sys_prompt = "You are the Red Team Agent. Attempt to exploit edge cases or bypass controls in the patch."
    
    res = await provider.generate(
        messages=[{"role": "user", "content": prompt}],
        system_prompt=sys_prompt,
        run_id=state.run_id,
        agent_id="red_team"
    )
    
    state.accumulated_cost += (res.metric.estimated_cost if res.metric else 0.0)
    state.accumulated_tokens += (res.input_tokens + res.output_tokens)
    
    state.red_team_feedback = res.content
    state.current_node = "reviewer"
    return state
