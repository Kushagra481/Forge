import json
from forge.agents.state import ForgeAgentState
from forge.providers.models import get_model_provider

async def code_engineer_node(state: ForgeAgentState) -> ForgeAgentState:
    """Code Engineer Agent: Generates unified diff patch to fix reported bug."""
    provider = get_model_provider()
    
    prompt = (
        f"Issue Title: {state.issue_title}\n"
        f"Root Cause Analysis:\n{state.suspected_root_cause}\n"
        f"Current Attempt: {state.retry_count + 1}"
    )
    sys_prompt = "You are the Principal Code Engineer Agent. Produce a unified git diff patch fixing the issue."
    
    res = await provider.generate(
        messages=[{"role": "user", "content": prompt}],
        system_prompt=sys_prompt,
        run_id=state.run_id,
        agent_id="code_engineer"
    )
    
    state.accumulated_cost += (res.metric.estimated_cost if res.metric else 0.0)
    state.accumulated_tokens += (res.input_tokens + res.output_tokens)
    
    try:
        data = json.loads(res.content)
        diff = data.get("diff", res.content)
    except Exception:
        diff = res.content
        
    state.current_diff = diff
    state.current_node = "verifier"
    return state
