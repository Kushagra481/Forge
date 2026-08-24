import networkx as nx
from typing import List, Dict, Any, Optional
from forge.intelligence.ast_parser import ASTSymbol, RepositoryASTParser

class SymbolGraph:
    """NetworkX powered symbol and dependency graph for code intelligence."""
    def __init__(self):
        self.graph = nx.DiGraph()

    def build_from_symbols(self, symbols: List[ASTSymbol]):
        self.graph.clear()
        
        # Add symbol nodes
        for sym in symbols:
            node_id = f"{sym.file_path}:{sym.name}"
            self.graph.add_node(
                node_id,
                name=sym.name,
                symbol_type=sym.symbol_type,
                file_path=sym.file_path,
                start_line=sym.start_line,
                end_line=sym.end_line,
                docstring=sym.docstring or ""
            )

        # Connect call edges
        name_to_nodes: Dict[str, List[str]] = {}
        for n, data in self.graph.nodes(data=True):
            s_name = data["name"]
            if s_name not in name_to_nodes:
                name_to_nodes[s_name] = []
            name_to_nodes[s_name].append(n)

        for sym in symbols:
            caller_id = f"{sym.file_path}:{sym.name}"
            for called_fn in sym.calls:
                if called_fn in name_to_nodes:
                    for callee_id in name_to_nodes[called_fn]:
                        if caller_id != callee_id:
                            self.graph.add_edge(caller_id, callee_id, relation="calls")

    def get_callers(self, symbol_name: str) -> List[str]:
        callers = []
        for n, data in self.graph.nodes(data=True):
            if data["name"] == symbol_name:
                predecessors = list(self.graph.predecessors(n))
                callers.extend(predecessors)
        return callers

    def get_summary(self) -> Dict[str, Any]:
        return {
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "density": round(nx.density(self.graph), 4) if self.graph.number_of_nodes() > 0 else 0.0
        }
