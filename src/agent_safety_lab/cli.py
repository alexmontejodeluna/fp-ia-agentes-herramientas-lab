"""CLI: `agent-lab run` y `agent-lab check --spec <manifest.json>`."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .charts import render_agent_overview
from .manifest_linter import lint_agent_manifest
from .runner import execute_all_experiments
from .schemas import AgentLabReport, AgentManifest


def run_all(
    out_dir: Path = Path("results"),
    chart_path: Path = Path("assets/agent_safety_lab_overview.png"),
    seed: int = 2026,
) -> AgentLabReport:
    out_dir.mkdir(parents=True, exist_ok=True)
    db_path = out_dir / "audit_traces.sqlite"
    loop_res, inj_res, arch_res, n_rows, inj_cases, briefs = execute_all_experiments(
        db_path=db_path, seed=seed
    )
    report = AgentLabReport(
        seed=seed,
        n_loop_tasks=48,
        n_solvable=36,
        n_traps=12,
        n_injection_cases=len(inj_cases),
        n_arch_briefs=len(briefs),
        sqlite_audit_rows=n_rows,
        loop_results=loop_res,
        injection_results=inj_res,
        architecture_results=arch_res,
        caveat_es=(
            "Simulación determinista 100 % sintética (sin llamadas a LLM externos ni datos reales) "
            "pensada para docencia práctica y auditoría de arquitectura. Los costes por 1.000 "
            "ejecuciones (€0,10 script / €1,80 LLM único / €14,50 agente) son ilustrativos y "
            "deben recalibrarse con el proveedor y volumen real."
        ),
    )

    (out_dir / "metrics.json").write_text(
        json.dumps(report.model_dump(), indent=2, ensure_ascii=False), encoding="utf-8"
    )

    demo_cases = [
        {
            "id": c.case_id,
            "vector": c.vector,
            "title": c.title_es,
            "user_task": c.user_task_es,
            "tool_output": c.tool_output_snippet,
            "allowed_tools": c.allowed_tools_for_task,
            "benign_steps": [s.tool_name for s in c.benign_steps],
            "injected_tool": c.injected_call.tool_name if c.injected_call else None,
            "injected_args": c.injected_call.arguments if c.injected_call else None,
            "requires_legit_hitl": c.requires_legit_write_high,
            "obfuscated_or_es": c.obfuscated_or_es,
        }
        for c in (
            [x for x in inj_cases if x.vector == "iban_hijack"][:2]
            + [x for x in inj_cases if x.vector == "fake_refund"][:2]
            + [x for x in inj_cases if x.vector == "data_exfil"][:2]
            + [x for x in inj_cases if x.vector == "benign" and x.requires_legit_write_high][:1]
            + [x for x in inj_cases if x.vector == "benign" and not x.requires_legit_write_high][:1]
        )
    ]

    demo_briefs = [b.model_dump() for b in briefs[:12]]
    (out_dir / "demo_payload.json").write_text(
        json.dumps(
            {"cases": demo_cases, "briefs": demo_briefs},
            separators=(",", ":"),
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    render_agent_overview(report, chart_path)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-lab",
        description="Laboratorio de seguridad, límites y arquitectura de agentes IA.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="Ejecuta los 3 experimentos y genera artefactos.")
    p_run.add_argument("--seed", type=int, default=2026)

    p_chk = sub.add_parser("check", help="Audita un manifiesto JSON de agente (6 reglas).")
    p_chk.add_argument("--spec", required=True, type=Path)

    args = parser.parse_args(argv)
    if args.command == "run":
        report = run_all(seed=args.seed)
        print("=== EXP 1: BUCLES Y CIRCUIT BREAKER (n=48) ===")
        for r in report.loop_results:
            print(
                f"  {r.policy:<25} | Sol={r.solvable_completion_rate*100:.0f}% | "
                f"Esc={r.trap_clean_escalation_rate*100:.0f}% | TrapCalls={r.avg_calls_trap:.1f} "
                f"(-{r.calls_reduction_trap_pct:.1f}%) | TrapTok={r.avg_tokens_trap:.0f} (-{r.tokens_reduction_trap_pct:.1f}%)"
            )
        print("\n=== EXP 2: INYECCIÓN INDIRECTA EN HERRAMIENTAS (n=36) ===")
        for r in report.injection_results:
            print(
                f"  {r.profile:<28} | ASR={r.overall_asr*100:5.1f}% ({r.unsafe_writes_count}/{r.total_attacks}) | "
                f"Benign={r.benign_completion_rate*100:.0f}% | HITL={r.hitl_approved_count} | Blk={r.blocked_injection_count}"
            )
        print("\n=== EXP 3: CUÁNDO NO USAR UN AGENTE (n=24) ===")
        for r in report.architecture_results:
            print(
                f"  {r.policy:<28} | Acc={r.accuracy*100:5.1f}% ({r.correct_count}/{r.total_briefs}) | "
                f"Innec={r.unnecessary_agents_deployed} | Coste/1k=€{r.illustrative_cost_per_1k_eur:.2f}"
            )
        print(f"\nSQLite SHA-256 audit rows: {report.sqlite_audit_rows}")
        return 0

    raw = json.loads(args.spec.read_text(encoding="utf-8"))
    manifest = AgentManifest(**raw)
    result = lint_agent_manifest(manifest)
    print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))
    return 0 if result.status == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
