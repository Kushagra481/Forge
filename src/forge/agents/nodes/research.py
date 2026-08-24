from forge.agents.state import ForgeAgentState, EvidenceItem
from forge.intelligence.hybrid_search import HybridCodeRetriever

async def research_node(state: ForgeAgentState) -> ForgeAgentState:
    """Research Agent: Gathers code snippets and evidence using hybrid retrieval."""
    retriever = HybridCodeRetriever(state.repository_path)
    search_query = f"{state.issue_title} {state.issue_description}"
    
    results = retriever.search(search_query, top_k=5)
    
    new_evidence = []
    for r in results:
        new_evidence.append(EvidenceItem(
            source="hybrid_search",
            file_path=r.file_path,
            line_numbers=[r.line_number],
            content=r.matched_snippet,
            relevance_score=r.score
        ))
        
    state.evidence.extend(new_evidence)
    state.current_node = "debugger"
    return state
