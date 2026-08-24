from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class EvidenceItem(BaseModel):
    source: str
    file_path: str
    line_numbers: List[int] = Field(default_factory=list)
    content: str
    relevance_score: float = 1.0

class PatchAttempt(BaseModel):
    attempt_number: int
    diff: str
    target_files: List[str] = Field(default_factory=list)
    verifier_passed: bool = False
    test_output: str = ""
    security_passed: bool = False
    security_violations: List[str] = Field(default_factory=list)

class ForgeAgentState(BaseModel):
    # Context Identifiers
    run_id: str = "run-001"
    repository_id: str = "repo-001"
    repository_path: str = "."
    issue_id: str = "issue-001"
    issue_title: str = "Fix issue in repository"
    issue_description: str = "Investigate and resolve problem reported in issue."
    
    # Workflow Execution State
    current_node: str = "planner"
    workflow_status: str = "running" # "running", "awaiting_approval", "completed", "failed"
    retry_count: int = 0
    max_retries: int = 3
    
    # Cost & Guardrails Tracking
    accumulated_cost: float = 0.0
    accumulated_tokens: int = 0
    max_allowed_cost: float = 2.00
    
    # Artifacts & Outputs
    plan_steps: List[str] = Field(default_factory=list)
    symbol_graph_summary: Dict[str, Any] = Field(default_factory=dict)
    evidence: List[EvidenceItem] = Field(default_factory=list)
    suspected_root_cause: Optional[str] = None
    
    # Patch Iterations
    patch_history: List[PatchAttempt] = Field(default_factory=list)
    current_diff: Optional[str] = None
    
    # Verification & Security Audits
    verification_logs: Optional[str] = None
    security_report: Dict[str, Any] = Field(default_factory=dict)
    red_team_feedback: Optional[str] = None
    reviewer_comments: List[str] = Field(default_factory=list)
    human_approved: Optional[bool] = None
