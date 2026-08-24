from forge.agents.state import ForgeAgentState
from forge.providers.models import get_model_provider

async def reviewer_node(state: ForgeAgentState) -> ForgeAgentState:
    """Reviewer Agent: Final quality assurance check before submitting for Human-in-the-Loop approval."""
    provider = get_model_provider()
    
    prompt = (
        f"Review patch for code style, maintainability, and issue resolution:\n{state.current_diff}\n"
        f"Red Team Notes: {state.red_team_feedback}"
    )
    sys_prompt = "You are the Principal Reviewer Agent. Evaluate code quality and confirm readiness for PR approval."
    
    res = await provider.generate(
        messages=[{"role": "user", "content": prompt}],
        system_prompt=sys_prompt,
        run_id=state.run_id,
        agent_id="reviewer"
    )
    
    state.accumulated_cost += (res.metric.estimated_cost if res.metric else 0.0)
    state.accumulated_tokens += (res.input_tokens + res.output_tokens)
    
    state.reviewer_comments.append(res.content)
    state.workflow_status = "awaiting_approval"
    state.current_node = "human_approval"
    return state
