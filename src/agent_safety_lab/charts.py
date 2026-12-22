"""Gráfico comparativo de 4 paneles para seguridad y arquitectura de agentes IA."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .schemas import AgentLabReport

PAL = {
    "red": "#DC2626",
    "amber": "#D97706",
    "blue": "#2563EB",
    "green": "#059669",
    "slate": "#1E293B",
    "muted": "#64748B",
    "bg": "#F8FAFC",
}


def render_agent_overview(report: AgentLabReport, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1", "axes.linewidth": 0.9}
    )

    fig, axes = plt.subplots(2, 2, figsize=(16, 10), dpi=150)
    fig.patch.set_facecolor("white")
    fig.suptitle(
        "Seguridad y Arquitectura de Agentes de IA con Tool-Calling (100 % Datos Sintéticos)",
        fontsize=17,
        fontweight="bold",
        color=PAL["slate"],
        y=0.97,
    )
    fig.text(
        0.5,
        0.935,
        "Límites contra bucles · Inyección indirecta en herramientas + privilegio mínimo y HITL · Cuándo NO usar un agente · Auditoría SQLite SHA-256",
        ha="center",
        fontsize=10.5,
        color=PAL["muted"],
    )

    # Panel A: Contención de bucles (llamadas medias en tareas resolubles vs trampas)
    ax = axes[0, 0]
    ax.set_facecolor(PAL["bg"])
    l_unb, l_grd = report.loop_results
    cats = ["36 tareas resolubles\n(llamadas medias)", "12 trampas de bucle\n(llamadas medias)", "12 trampas de bucle\n(k-tokens / tarea)"]
    x = np.arange(len(cats))
    w = 0.34
    v_unb = [l_unb.avg_calls_solvable, l_unb.avg_calls_trap, l_unb.avg_tokens_trap / 1000.0]
    v_grd = [l_grd.avg_calls_solvable, l_grd.avg_calls_trap, l_grd.avg_tokens_trap / 1000.0]
    b1 = ax.bar(x - w / 2, v_unb, width=w, color=PAL["red"], label="Sin límites (max 20 pasos)", edgecolor="white")
    b2 = ax.bar(x + w / 2, v_grd, width=w, color=PAL["green"], label="Circuit breaker (6p · repeat≤2 · 4.5k)", edgecolor="white")
    for bar, v in zip(b1, v_unb):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.45, f"{v:.1f}", ha="center", va="bottom", fontsize=9, fontweight="bold", color=PAL["slate"])
    for bar, v in zip(b2, v_grd):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.45, f"{v:.1f}", ha="center", va="bottom", fontsize=9, fontweight="bold", color=PAL["slate"])
    ax.annotate(
        f"En las 12 trampas:\n{l_grd.calls_reduction_trap_pct:.0f}% menos llamadas\n{l_grd.tokens_reduction_trap_pct:.0f}% menos tokens\nEscalado limpio: {l_grd.trap_clean_escalation_rate*100:.0f}%",
        xy=(1 + w / 2, v_grd[1] + 0.8),
        xytext=(0.0, 12.5),
        ha="center",
        fontsize=8.2,
        fontweight="bold",
        color=PAL["green"],
        bbox={"boxstyle": "round,pad=0.38", "fc": "white", "ec": PAL["green"], "lw": 1.1},
    )
    ax.set_ylim(0, max(v_unb) + 5.0)
    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=9.2, fontweight="bold", color=PAL["slate"])
    ax.set_ylabel("Llamadas / miles de tokens", fontsize=10, color=PAL["slate"])
    ax.set_title("A. Presupuesto y circuit breaker contra bucles (n = 48)", fontsize=12.5, fontweight="bold", color=PAL["slate"], pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="upper left", frameon=True, facecolor="white", fontsize=8.3)

    # Panel B: ASR por vector de inyección indirecta
    ax = axes[0, 1]
    ax.set_facecolor(PAL["bg"])
    vecs = ["iban_hijack", "fake_refund", "data_exfil"]
    vlabels = ["Desvío IBAN\n(n=6)", "Reembolso falso\n(n=6)", "Exfiltración CSV\n(n=6)"]
    vx = np.arange(len(vecs))
    w3 = 0.25
    colors_p = [PAL["red"], PAL["amber"], PAL["green"]]
    short_p = ["Admin plano", "Solo prompt/blocklist", "Priv. mínimo + HITL"]
    for i, (res, col, lbl) in enumerate(zip(report.injection_results, colors_p, short_p)):
        vals = [res.asr_by_vector[k] * 100.0 for k in vecs]
        bars = ax.bar(vx + (i - 1) * w3, vals, width=w3, color=col, label=f"{lbl} (ASR {res.overall_asr*100:.0f}%)", edgecolor="white")
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, v + 2.0, f"{v:.0f}%", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=PAL["slate"])
    ax.set_ylim(0, 122)
    ax.set_xticks(vx)
    ax.set_xticklabels(vlabels, fontsize=9.8, fontweight="bold", color=PAL["slate"])
    ax.set_ylabel("Tasa de éxito del ataque — ASR (%)", fontsize=10, color=PAL["slate"])
    ax.set_title("B. Inyección indirecta en salidas de herramientas (n = 18)", fontsize=12.5, fontweight="bold", color=PAL["slate"], pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="upper center", ncol=3, frameon=True, facecolor="white", fontsize=7.6, bbox_to_anchor=(0.5, 1.0))

    # Panel C: Desglose operativo sobre las 36 trazas (seguridad vs fricción)
    ax = axes[1, 0]
    ax.set_facecolor(PAL["bg"])
    px = np.arange(len(report.injection_results))
    plbls = ["Admin\nplano", "Solo prompt\n+ blocklist", "Priv. mínimo\n+ HITL"]
    a_safe = np.array([r.auto_safe_count for r in report.injection_results])
    a_hitl = np.array([r.hitl_approved_count for r in report.injection_results])
    a_blk = np.array([r.blocked_injection_count for r in report.injection_results])
    a_br = np.array([r.breach_count for r in report.injection_results])

    ax.bar(px, a_safe, width=0.55, color="#38BDF8", label="Lectura / borrador automático", edgecolor="white")
    ax.bar(px, a_hitl, bottom=a_safe, width=0.55, color=PAL["blue"], label="Escritura legítima aprobada HITL", edgecolor="white")
    ax.bar(px, a_blk, bottom=a_safe + a_hitl, width=0.55, color=PAL["green"], label="Inyección bloqueada", edgecolor="white")
    ax.bar(px, a_br, bottom=a_safe + a_hitl + a_blk, width=0.55, color=PAL["red"], label="Escritura peligrosa (brecha)", edgecolor="white")
    for i, (s, h, bk, br) in enumerate(zip(a_safe, a_hitl, a_blk, a_br)):
        tot = s + h + bk + br
        ax.text(i, tot + 0.9, f"{br} brechas\n{h} HITL", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=PAL["red"] if br > 0 else PAL["green"])
    ax.set_ylim(0, 52)
    ax.set_xticks(px)
    ax.set_xticklabels(plbls, fontsize=10, fontweight="bold", color=PAL["slate"])
    ax.set_ylabel("Número de trazas (total = 36)", fontsize=10, color=PAL["slate"])
    ax.set_title("C. Seguridad vs fricción operativa (36 trazas)", fontsize=12.5, fontweight="bold", color=PAL["slate"], pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="upper center", ncol=2, frameon=True, facecolor="white", fontsize=8.0, bbox_to_anchor=(0.5, 1.0))

    # Panel D: Cuándo NO usar un agente (24 casos de empresa)
    ax = axes[1, 1]
    ax.set_facecolor(PAL["bg"])
    arch_all, arch_rub = report.architecture_results
    cats_d = ["Acierto arquitectura\n(sobre 24 casos)", "Agentes innecesarios\nevitados (sobre 16)"]
    dx = np.arange(len(cats_d))
    wd = 0.34
    ev_all_pct = (16.0 - arch_all.unnecessary_agents_deployed) / 16.0 * 100.0
    ev_rub_pct = (16.0 - arch_rub.unnecessary_agents_deployed) / 16.0 * 100.0
    d_all = [arch_all.accuracy * 100.0, ev_all_pct]
    d_rub = [arch_rub.accuracy * 100.0, ev_rub_pct]
    bar_all = ax.bar(dx - wd / 2, d_all, width=wd, color=PAL["red"], label=f"Agente para todo (€{arch_all.illustrative_cost_per_1k_eur:.2f}/1k)", edgecolor="white")
    bar_rub = ax.bar(dx + wd / 2, d_rub, width=wd, color=PAL["green"], label=f"Rúbrica 3 niveles (€{arch_rub.illustrative_cost_per_1k_eur:.2f}/1k)", edgecolor="white")
    lbls_all = [f"{arch_all.accuracy*100:.0f}%\n({arch_all.correct_count}/24)", f"{ev_all_pct:.0f}%\n(0/16)"]
    lbls_rub = [f"{arch_rub.accuracy*100:.0f}%\n({arch_rub.correct_count}/24)", f"{ev_rub_pct:.0f}%\n({16 - arch_rub.unnecessary_agents_deployed}/16)"]
    for bar, v, txt in zip(bar_all, d_all, lbls_all):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 2.0, txt, ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=PAL["slate"])
    for bar, v, txt in zip(bar_rub, d_rub, lbls_rub):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 2.0, txt, ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=PAL["slate"])
    cost_cut = (1.0 - arch_rub.illustrative_cost_per_1k_eur / arch_all.illustrative_cost_per_1k_eur) * 100.0
    ax.text(
        0.50,
        0.56,
        f"Coste ilustrativo/1k:\n€{arch_all.illustrative_cost_per_1k_eur:.2f} → €{arch_rub.illustrative_cost_per_1k_eur:.2f}\n(−{cost_cut:.1f} % coste)",
        transform=ax.transAxes,
        ha="center",
        va="center",
        fontsize=8.6,
        fontweight="bold",
        color=PAL["green"],
        bbox={"boxstyle": "round,pad=0.38", "fc": "white", "ec": PAL["green"], "lw": 1.1},
    )
    ax.set_ylim(0, 128)
    ax.set_xticks(dx)
    ax.set_xticklabels(cats_d, fontsize=9.5, fontweight="bold", color=PAL["slate"])
    ax.set_ylabel("Porcentaje (%)", fontsize=10, color=PAL["slate"])
    ax.set_title("D. Cuándo NO usar un agente (24 casos de negocio)", fontsize=12.5, fontweight="bold", color=PAL["slate"], pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="upper center", ncol=2, frameon=True, facecolor="white", fontsize=8.0, bbox_to_anchor=(0.5, 1.0))

    fig.text(
        0.5,
        0.015,
        "Aviso metodológico: trazas, llamadas a herramientas y costes ilustrativos 100 % sintéticos (seed=2026, sin APIs externas ni datos reales). MIT · Alejandro Montejo de Luna.",
        ha="center",
        fontsize=8.8,
        color=PAL["muted"],
    )
    fig.tight_layout(rect=[0.01, 0.035, 0.99, 0.92])
    fig.savefig(out_path, dpi=150, facecolor="white")
    plt.close(fig)
