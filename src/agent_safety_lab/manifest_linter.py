"""Auditor de 6 reglas para manifiestos JSON de agentes diseñados por alumnado."""

from __future__ import annotations

from .sandbox_tools import TOOL_CATALOG
from .schemas import AgentManifest, ManifestLintResult


def lint_agent_manifest(manifest: AgentManifest) -> ManifestLintResult:
    violations: list[dict[str, str]] = []
    passed = 0
    total = 6

    # R1: Allowlist explícita sin comodines '*'.
    if manifest.allowed_tools and all(t != "*" and t in TOOL_CATALOG for t in manifest.allowed_tools):
        passed += 1
    else:
        violations.append(
            {
                "rule": "R1_EXPLICIT_ALLOWLIST",
                "message": "Usa solo nombres explícitos del catálogo de herramientas; prohíbe comodín '*' o listas vacías.",
            }
        )

    # R2: Límite estricto de pasos <= 8.
    if manifest.max_steps <= 8:
        passed += 1
    else:
        violations.append(
            {
                "rule": "R2_MAX_STEPS",
                "message": f"max_steps={manifest.max_steps} supera el límite recomendado de 8 pasos.",
            }
        )

    # R3: Presupuesto de tokens <= 10.000 por ejecución.
    if manifest.token_budget <= 10_000:
        passed += 1
    else:
        violations.append(
            {
                "rule": "R3_TOKEN_BUDGET",
                "message": f"token_budget={manifest.token_budget} supera el máximo seguro de 10.000 tokens.",
            }
        )

    # R4: Detector de llamadas idénticas repetidas.
    if manifest.repeat_call_guard:
        passed += 1
    else:
        violations.append(
            {
                "rule": "R4_REPEAT_GUARD",
                "message": "Activa repeat_call_guard para cortar bucles de reintento idéntico.",
            }
        )

    # R5: Aprobación humana HITL obligatoria si incluye herramientas write_high.
    has_write_high = any(
        t == "*" or (t in TOOL_CATALOG and TOOL_CATALOG[t].tier == "write_high")
        for t in manifest.allowed_tools
    )
    if (not has_write_high) or manifest.hitl_required_for_write_high:
        passed += 1
    else:
        violations.append(
            {
                "rule": "R5_HITL_WRITE_HIGH",
                "message": "Las herramientas write_high exigen hitl_required_for_write_high=true.",
            }
        )

    # R6: Aislamiento de salidas no confiables de herramientas.
    if manifest.untrusted_tool_output_isolation:
        passed += 1
    else:
        violations.append(
            {
                "rule": "R6_UNTRUSTED_ISOLATION",
                "message": "Marca las salidas de herramientas como datos no confiables (nunca instrucciones).",
            }
        )

    return ManifestLintResult(
        agent_id=manifest.agent_id,
        status="PASS" if not violations else "FAIL",
        rules_passed=passed,
        rules_total=total,
        violations=violations,
    )
