from typing import Dict, Any, Literal
from langgraph.graph import StateGraph, END

from forge.agents.state import ForgeAgentState
from forge.agents.nodes.planner import planner_node
from forge.agents.nodes.repo_intel import repo_intel_node
from forge.agents.nodes.research import research_node
from forge.agents.nodes.debugger import debugger_node
from forge.agents.nodes.code_engineer import code_engineer_node
from forge.agents.nodes.verifier import verifier_node
from forge.agents.nodes.security import security_node
from forge.agents.nodes.red_team import red_team_node
from forge.agents.nodes.reviewer import reviewer_node

def route_verification(state: ForgeAgentState) -> str:
    """Conditional routing based on verification test results and budget limits."""
    # Check cost budget ceiling
    if state.accumulated_cost > state.max_allowed_cost:
        state.workflow_status = "failed"
        return "failed"
        
    if state.current_node == "failed":
        return "failed"
    elif state.current_node == "debugger":
        return "debugger"
    elif state.current_node == "security":
        return "security"
    return "verifier"

def create_forge_graph():
    """Builds and compiles the complete FORGE multi-agent execution graph."""
    builder = StateGraph(ForgeAgentState)

    # Register all 9 Agent Nodes
    builder.add_node("planner", planner_node)
    builder.add_node("repo_intel", repo_intel_node)
    builder.add_node("research", research_node)
    builder.add_node("debugger", debugger_node)
    builder.add_node("code_engineer", code_engineer_node)
    builder.add_node("verifier", verifier_node)
    builder.add_node("security", security_node)
    builder.add_node("red_team", red_team_node)
    builder.add_node("reviewer", reviewer_node)

    # Linear Pipeline Edges
    builder.set_entry_point("planner")
    builder.add_edge("planner", "repo_intel")
    builder.add_edge("repo_intel", "research")
    builder.add_edge("research", "debugger")
    builder.add_edge("debugger", "code_engineer")
    builder.add_edge("code_engineer", "verifier")

    # Conditional Feedback Loop after Verification
    builder.add_conditional_edges(
        "verifier",
        route_verification,
        {
            "security": "security",
            "debugger": "debugger",
            "failed": END
        }
    )

    builder.add_edge("security", "red_team")
    builder.add_edge("red_team", "reviewer")
    builder.add_edge("reviewer", END)

    return builder.compile()

forge_agent_graph = create_forge_graph()
