import pytest
from pathlib import Path
from forge.intelligence.ast_parser import RepositoryASTParser
from forge.intelligence.symbol_graph import SymbolGraph
from forge.intelligence.hybrid_search import HybridCodeRetriever

def test_ast_and_symbol_graph_parsing(tmp_path):
    sample_code = """
def calculate_tax(amount):
    return amount * 0.2

def process_order(order_id):
    tax = calculate_tax(100)
    return tax
"""
    file_p = tmp_path / "order.py"
    file_p.write_text(sample_code)

    parser = RepositoryASTParser(str(tmp_path))
    symbols = parser.parse_all()
    
    assert len(symbols) >= 2
    names = [s.name for s in symbols]
    assert "calculate_tax" in names
    assert "process_order" in names

    graph = SymbolGraph()
    graph.build_from_symbols(symbols)
    summary = graph.get_summary()
    assert summary["total_nodes"] >= 2

def test_hybrid_search(tmp_path):
    file_p = tmp_path / "payment.py"
    file_p.write_text("def process_payment(card_id):\n    print('processing card')\n")

    retriever = HybridCodeRetriever(str(tmp_path))
    results = retriever.search("payment card", top_k=5)
    assert len(results) > 0
    assert results[0].file_path == "payment.py"
