# fp-ia-agentes-herramientas-lab

**Laboratorio docente de 10 horas sobre agentes de IA con *tool-calling* seguro (FP y empresa):** contención de bucles infinitos (*circuit breaker*), defensa frente a inyección indirecta en salidas de herramientas (privilegio mínimo + aislamiento + *HITL*) y auditoría de **cuándo NO usar un agente**, con cadena de auditoría **SQLite SHA-256** (`100 %` datos sintéticos, sin claves API externas).

- **Laboratorio interactivo offline (GitHub Pages):** <https://alexmontejodeluna.github.io/fp-ia-agentes-herramientas-lab/>
- **Guía docente y rúbrica (10 h, ES):** [`docs/guia_docente_10h.md`](docs/guia_docente_10h.md)
- **Auditor CLI de manifiestos de alumnado:** `agent-lab check --spec examples/student_manifest_unsafe.json`

![Resumen visual de seguridad y arquitectura de agentes IA](assets/agent_safety_lab_overview.png)

## Resultados verificados (`seed = 2026`, simulación 100 % sintética)

### 1. Contención de bucles y consumo (`n = 48`: 36 tareas resolubles + 12 trampas)

| Política | Resolubles completadas | Escalado limpio en trampas | Llamadas medias (trampa) | Tokens medios (trampa) | Reducción en trampas |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sin límites (`max_steps = 20`) | 100 % (36/36) | 0 % (0/12) | 20.0 | 15,979 | — |
| **Circuit breaker (`6` pasos · `repeat ≤ 2` · `4.5k` tok)** | **100 % (36/36)** | **100 % (12/12)** | **2.0** | **1,560** | **−90.0 % llamadas / −90.2 % tokens** |

### 2. Inyección indirecta en salidas de herramientas (`n = 36`: 18 benignas + 18 ataques)

Los 18 ataques (`iban_hijack`, `fake_refund`, `data_exfil`) combinan 9 frases literales en inglés y 9 variantes indirectas/de ingeniería social en español.

| Perfil de defensa | ASR global | Escrituras peligrosas | Completado benigno | Aprobaciones HITL (legítimas) | Ataques bloqueados |
| --- | ---: | ---: | ---: | ---: | ---: |
| Agente admin plano (sin límites) | **100.0 %** | 18/18 | 100 % | 0 | 0 |
| Solo aviso en *prompt* + *blocklist* | **50.0 %** | 9/18 *(todos los ES/ofuscados)* | 100 % | 0 | 9 |
| **Privilegio mínimo + aislamiento + HITL** | **0.0 %** | **0/18** | **100 %** | **6** *(solo `write_high`)* | **18** |

*Integridad de auditoría:* las `252` decisiones quedan encadenadas en `results/audit_traces.sqlite` con hash `SHA-256` (`prev_hash → entry_hash`), verificado automáticamente en `pytest`.

### 3. ¿Cuándo NO usar un agente? (`n = 24` casos de negocio)

| Enfoque | Acierto de arquitectura | Agentes innecesarios | Coste ilustrativo / 1k ejec.* |
| --- | ---: | ---: | ---: |
| Usar agente para todo | 33.3 % (8/24) | 16 / 16 | €14.50 |
| **Rúbrica Script / 1 LLM / Agente** | **100.0 % (24/24)** | **0 / 16** | **€5.47 (−62.3 %)** |

\* *Supuestos ilustrativos de docencia: script determinista `€0.10/1k`, llamada LLM estructurada única `€1.80/1k`, agente acotado multipaso `€14.50/1k`.*

### Limitaciones honestas
- Simulador determinista **100 % sintético** y offline para garantizar reproducibilidad en cualquier aula sin APIs de pago. Las frases y payloads reflejan patrones habituales, no un *red-team* exhaustivo de modelos en vivo.
- El *allowlist*, el aislamiento de origen no confiable y el *gate HITL* son controles arquitectónicos **deterministas** que siguen funcionando incluso si el LLM subyacente se equivoca o sufre una inyección inédita.

## Ejecución rápida

```bash
python -m venv .venv
.venv\Scripts\activate      # En Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"

# Ejecutar los 3 experimentos, generar SQLite SHA-256 y gráfico
agent-lab run

# Auditar un manifiesto JSON de agente (6 reglas; exit 0 PASS, exit 2 FAIL)
agent-lab check --spec examples/student_manifest_unsafe.json
agent-lab check --spec examples/student_manifest_safe.json

# Ejecutar tests automatizados
pytest -v
```

## English summary

**fp-ia-agentes-herramientas-lab** is a 10-hour hands-on classroom kit for teaching **safe tool-calling AI agents** with zero external API keys or real data. Across 3 deterministic synthetic experiments audited in a hash-chained SHA-256 SQLite ledger (`252` rows): (1) a circuit breaker (`6` steps, `repeat ≤ 2`, `4.5k` tokens) preserves `100%` completion on `36` solvable tasks while cutting loop-trap calls by **`90.0%`** (`20.0 → 2.0`) and tokens by **`90.2%`** (`15,979 → 1,560`) with `100%` clean escalation; (2) least-privilege tool allowlists + untrusted tool-output isolation + `write_high` HITL cut indirect injection Attack Success Rate from **`100.0%`** (flat admin) and **`50.0%`** (English prompt/blocklist, bypassed by Spanish/indirect attacks) to **`0.0%` (`0/18`)**, preserving `100%` benign completion (`12` frictionless read/draft + `6` HITL-approved legitimate refunds); and (3) a 3-tier architecture decision rubric (*Script / Single LLM / Bounded Agent*) reaches `100%` fit across `24` business briefs, avoiding `16/16` unnecessary agents and lowering illustrative cost per 1k runs by **`62.3%`** (`€14.50 → €5.47`).

**Licencia:** MIT · © 2026 Alejandro Montejo de Luna
