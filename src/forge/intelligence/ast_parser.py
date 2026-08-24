import ast
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class ASTSymbol(BaseModel):
    name: str
    symbol_type: str # "function", "class", "method", "import"
    file_path: str
    start_line: int
    end_line: int
    docstring: Optional[str] = None
    calls: List[str] = Field(default_factory=list)

class RepositoryASTParser:
    def __init__(self, repo_dir: str):
        self.repo_dir = Path(repo_dir)

    def parse_python_file(self, file_path: Path) -> List[ASTSymbol]:
        symbols: List[ASTSymbol] = []
        try:
            rel_path = str(file_path.relative_to(self.repo_dir))
            code = file_path.read_text(encoding="utf-8", errors="replace")
            tree = ast.parse(code, filename=str(file_path))

            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    doc = ast.get_docstring(node)
                    calls = [
                        n.func.id for n in ast.walk(node) 
                        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                    ]
                    symbols.append(ASTSymbol(
                        name=node.name,
                        symbol_type="function",
                        file_path=rel_path,
                        start_line=node.lineno,
                        end_line=getattr(node, 'end_lineno', node.lineno),
                        docstring=doc,
                        calls=calls
                    ))
                elif isinstance(node, ast.ClassDef):
                    doc = ast.get_docstring(node)
                    symbols.append(ASTSymbol(
                        name=node.name,
                        symbol_type="class",
                        file_path=rel_path,
                        start_line=node.lineno,
                        end_line=getattr(node, 'end_lineno', node.lineno),
                        docstring=doc
                    ))
        except Exception:
            pass
        return symbols

    def parse_all(self) -> List[ASTSymbol]:
        all_symbols: List[ASTSymbol] = []
        if not self.repo_dir.exists():
            return all_symbols

        ignored_dirs = {".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist", ".pytest_cache", ".agents", ".gemini"}
        for root, dirs, files in os.walk(self.repo_dir):
            # Prune ignored directories in-place to avoid walking into them
            dirs[:] = [d for d in dirs if d not in ignored_dirs]
            for file in files:
                if file.endswith(".py"):
                    full_p = Path(root) / file
                    all_symbols.extend(self.parse_python_file(full_p))
        return all_symbols
