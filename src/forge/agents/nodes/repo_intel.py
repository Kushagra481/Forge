from forge.agents.state import ForgeAgentState
from forge.intelligence.ast_parser import RepositoryASTParser
from forge.intelligence.symbol_graph import SymbolGraph

async def repo_intel_node(state: ForgeAgentState) -> ForgeAgentState:
    """Repository Intelligence Agent: Builds AST symbol table and NetworkX graph."""
    parser = RepositoryASTParser(state.repository_path)
    symbols = parser.parse_all()
    
    graph = SymbolGraph()
    graph.build_from_symbols(symbols)
    
    state.symbol_graph_summary = graph.get_summary()
    state.current_node = "research"
    return state
