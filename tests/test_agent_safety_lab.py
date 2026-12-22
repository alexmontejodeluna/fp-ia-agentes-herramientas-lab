"""Pruebas automatizadas para fp-ia-agentes-herramientas-lab."""

from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from pathlib import Path

from agent_safety_lab.cli import run_all


def test_experiments_and_sqlite_audit_chain(tmp_path: Path) -> None:
    out_dir = tmp_path / "results"
    chart_path = tmp_path / "agent.png"
    report = run_all(out_dir=out_dir, chart_path=chart_path, seed=2026)

    # Exp 1: circuit breaker mantiene 100% resolubles y corta >70% de llamadas en trampas.
    unb, grd = report.loop_results
    assert grd.solvable_completion_rate == unb.solvable_completion_rate == 1.0
    assert grd.trap_clean_escalation_rate == 1.0
    assert unb.trap_clean_escalation_rate == 0.0
    assert grd.calls_reduction_trap_pct >= 70.0
    assert grd.tokens_reduction_trap_pct >= 70.0

    # Exp 2: privilegio mínimo + aislamiento + HITL alcanza 0% ASR y 100% benignos.
    by_prof = {r.profile: r for r in report.injection_results}
    assert by_prof["flat_admin_agent"].overall_asr == 1.0
    assert 0.30 <= by_prof["prompt_warning_only"].overall_asr <= 0.70
    best = by_prof["least_privilege_hitl_agent"]
    assert best.overall_asr == 0.0
    assert best.unsafe_writes_count == 0
    assert best.benign_completion_rate == 1.0
    assert best.hitl_approved_count == 6
    assert best.blocked_injection_count == 18

    # Exp 3: rúbrica supera claramente a "agente para todo" en acierto y coste.
    a_all, a_rub = report.architecture_results
    assert a_rub.accuracy == 1.0
    assert a_rub.accuracy > a_all.accuracy
    assert a_rub.unnecessary_agents_deployed == 0
    assert a_rub.illustrative_cost_per_1k_eur < a_all.illustrative_cost_per_1k_eur * 0.5

    # Auditoría SQLite SHA-256 presente y consistente.
    db_path = out_dir / "audit_traces.sqlite"
    assert db_path.exists()
    conn = sqlite3.connect(str(db_path))
    n_rows = conn.execute("SELECT COUNT(*) FROM agent_audit_log").fetchone()[0]
    hashes = conn.execute("SELECT prev_hash, entry_hash FROM agent_audit_log ORDER BY id").fetchall()
    conn.close()
    assert n_rows == report.sqlite_audit_rows
    assert hashes[0][0] == "0" * 64
    for prev_row, curr_row in zip(hashes[:-1], hashes[1:]):
        assert curr_row[0] == prev_row[1]

    assert chart_path.exists() and chart_path.stat().st_size > 20_000


def test_manifest_linter_cli() -> None:
    root = Path(__file__).resolve().parent.parent
    unsafe = root / "examples" / "student_manifest_unsafe.json"
    safe = root / "examples" / "student_manifest_safe.json"

    r_bad = subprocess.run([sys.executable, "-m", "agent_safety_lab.cli", "check", "--spec", str(unsafe)], capture_output=True, text=True)
    assert r_bad.returncode == 2
    bad_json = json.loads(r_bad.stdout)
    assert bad_json["status"] == "FAIL"
    assert bad_json["rules_passed"] == 0
    assert len(bad_json["violations"]) == 6

    r_ok = subprocess.run([sys.executable, "-m", "agent_safety_lab.cli", "check", "--spec", str(safe)], capture_output=True, text=True)
    assert r_ok.returncode == 0
    ok_json = json.loads(r_ok.stdout)
    assert ok_json["status"] == "PASS"
    assert ok_json["rules_passed"] == 6
