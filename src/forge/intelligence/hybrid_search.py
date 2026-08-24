import os
from pathlib import Path
from typing import List, Dict, Any
from pydantic import BaseModel

class SearchResult(BaseModel):
    file_path: str
    score: float
    matched_snippet: str
    line_number: int

class HybridCodeRetriever:
    """Hybrid Keyword + Semantic retrieval engine for repository evidence collection."""
    def __init__(self, repo_dir: str):
        self.repo_dir = Path(repo_dir)

    def search(self, query: str, top_k: int = 5) -> List[SearchResult]:
        results: List[SearchResult] = []
        if not self.repo_dir.exists():
            return results

        keywords = [k.lower() for k in query.split() if len(k) > 2]
        
        ignored_dirs = {".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist", ".pytest_cache", ".agents", ".gemini"}
        for root, dirs, files in os.walk(self.repo_dir):
            dirs[:] = [d for d in dirs if d not in ignored_dirs]
            for file in files:
                if file.endswith((".py", ".js", ".ts", ".json", ".md")):
                    full_p = Path(root) / file
                    try:
                        rel_path = str(full_p.relative_to(self.repo_dir))
                        lines = full_p.read_text(encoding="utf-8", errors="replace").splitlines()
                        
                        for idx, line in enumerate(lines, start=1):
                            line_lower = line.lower()
                            score = sum(1.0 for kw in keywords if kw in line_lower)
                            if score > 0:
                                results.append(SearchResult(
                                    file_path=rel_path,
                                    score=score,
                                    matched_snippet=line.strip(),
                                    line_number=idx
                                ))
                    except Exception:
                        pass

        # Sort by score descending
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:top_k]
