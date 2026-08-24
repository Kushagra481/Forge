import pytest
from forge.agents.state import ForgeAgentState
from forge.agents.graph import forge_agent_graph

@pytest.mark.asyncio
async def test_forge_agent_graph_execution(tmp_path):
    initial = ForgeAgentState(
        run_id="test-run-123",
        repository_id="test-repo",
        repository_path=str(tmp_path),
        issue_id="test-issue",
        issue_title="Fix calculation error in math module",
        issue_description="When calling add(2, 2) it returns 5 instead of 4.",
        max_allowed_cost=2.00
    )

    final_state = await forge_agent_graph.ainvoke(initial.model_dump())
    
    assert final_state["workflow_status"] in ["awaiting_approval", "completed"]
    assert len(final_state["plan_steps"]) > 0
    assert final_state["current_diff"] is not None
    assert final_state["accumulated_tokens"] > 0
    assert len(final_state["patch_history"]) >= 1
