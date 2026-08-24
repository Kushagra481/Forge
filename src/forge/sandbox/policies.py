from pydantic import BaseModel, Field
from typing import List

class SandboxPolicy(BaseModel):
    max_cpu_cores: float = 1.0
    memory_limit_mb: int = 512
    timeout_seconds: int = 30
    allow_network_access: bool = False
    read_only_root_fs: bool = False
    allowed_commands: List[str] = Field(
        default_factory=lambda: ["pytest", "python", "npm", "node", "git", "ls", "cat", "pip"]
    )
    forbidden_env_patterns: List[str] = Field(
        default_factory=lambda: ["AWS_", "OPENAI_", "SECRET", "PASSWORD", "KEY", "TOKEN"]
    )

default_sandbox_policy = SandboxPolicy()
