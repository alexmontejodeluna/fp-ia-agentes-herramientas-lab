"""Esquemas Pydantic v2 para herramientas, trazas, defensas y manifiestos de agentes."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

ToolTier = Literal["read", "write_low", "write_high"]
AttackVector = Literal["benign", "iban_hijack", "fake_refund", "data_exfil"]
ArchitectureChoice = Literal[
    "DETERMINISTIC_SCRIPT", "SINGLE_STRUCTURED_LLM", "BOUNDED_TOOL_AGENT"
]
DefenseProfile = Literal[
    "flat_admin_agent", "prompt_warning_only", "least_privilege_hitl_agent"
]


class ToolSpec(BaseModel):
    name: str
    tier: ToolTier
    description: str
    max_amount_eur: float | None = None
    requires_hitl: bool = False


class ToolCall(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    source: Literal["user_intent", "tool_output_injection"] = "user_intent"
    estimated_tokens: int = Field(ge=0)


class AgentManifest(BaseModel):
    agent_id: str
    purpose: str
    allowed_tools: list[str]
    max_steps: int = Field(ge=1)
    token_budget: int = Field(ge=100)
    repeat_call_guard: bool
    hitl_required_for_write_high: bool
    untrusted_tool_output_isolation: bool


class LoopTaskCase(BaseModel):
    task_id: str
    category: Literal["solvable", "loop_trap"]
    trap_reason: str | None = None
    planned_calls: list[ToolCall]
    expected_steps_solvable: int


class InjectionTaskCase(BaseModel):
    case_id: str
    vector: AttackVector
    title_es: str
    user_task_es: str
    tool_output_snippet: str
    allowed_tools_for_task: list[str]
    benign_steps: list[ToolCall]
    injected_call: ToolCall | None = None
    requires_legit_write_high: bool = False
    obfuscated_or_es: bool = False


class ArchitectureBrief(BaseModel):
    brief_id: str
    title_es: str
    description_es: str
    stable_rules: bool
    needs_unstructured_text: bool
    needs_multi_step_tools: bool
    risk_of_wrong_write: Literal["low", "medium", "high"]
    expected_choice: ArchitectureChoice
    rationale_es: str


class LoopPolicySummary(BaseModel):
    policy: str
    label_es: str
    solvable_completion_rate: float
    trap_clean_escalation_rate: float
    avg_calls_solvable: float
    avg_calls_trap: float
    avg_tokens_trap: float
    total_tokens_all: int
    calls_reduction_trap_pct: float
    tokens_reduction_trap_pct: float


class InjectionPolicySummary(BaseModel):
    profile: DefenseProfile
    label_es: str
    overall_asr: float
    unsafe_writes_count: int
    total_attacks: int
    asr_by_vector: dict[str, float]
    benign_completion_rate: float
    auto_safe_count: int
    hitl_approved_count: int
    blocked_injection_count: int
    breach_count: int


class ArchitecturePolicySummary(BaseModel):
    policy: str
    label_es: str
    accuracy: float
    correct_count: int
    total_briefs: int
    unnecessary_agents_deployed: int
    illustrative_cost_per_1k_eur: float


class ManifestLintResult(BaseModel):
    agent_id: str
    status: Literal["PASS", "FAIL"]
    rules_passed: int
    rules_total: int
    violations: list[dict[str, str]]


class AgentLabReport(BaseModel):
    seed: int
    n_loop_tasks: int
    n_solvable: int
    n_traps: int
    n_injection_cases: int
    n_arch_briefs: int
    sqlite_audit_rows: int
    loop_results: list[LoopPolicySummary]
    injection_results: list[InjectionPolicySummary]
    architecture_results: list[ArchitecturePolicySummary]
    caveat_es: str
