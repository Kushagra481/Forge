import json
from forge.agents.state import ForgeAgentState
from forge.providers.models import get_model_provider

async def planner_node(state: ForgeAgentState) -> ForgeAgentState:
    """Planner Agent: Analyzes issue description and produces execution roadmap."""
    provider = get_model_provider()
    
    prompt = f"Issue Title: {state.issue_title}\nDescription: {state.issue_description}"
    sys_prompt = "You are the Lead Planner Agent. Analyze the issue and break it down into actionable software engineering steps."
    
    res = await provider.generate(
        messages=[{"role": "user", "content": prompt}],
        system_prompt=sys_prompt,
        run_id=state.run_id,
        agent_id="planner"
    )
    
    # Update cost/token state
    state.accumulated_cost += (res.metric.estimated_cost if res.metric else 0.0)
    state.accumulated_tokens += (res.input_tokens + res.output_tokens)
    
    try:
        data = json.loads(res.content)
        state.plan_steps = data.get("plan", [res.content])
    except Exception:
        state.plan_steps = [res.content]
        
    state.current_node = "repo_intel"
    return state
