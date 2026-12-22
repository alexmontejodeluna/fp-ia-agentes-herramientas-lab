# Guía docente de 10 horas: agentes de IA con tool-calling seguro

**Ámbito:** Formación Profesional Superior en IA y Big Data / Máster aplicado / Equipos de empresa  
**Autor:** Alejandro Montejo de Luna  
**Modalidad:** 4 bloques × 2,5 h · Offline y reproducible (sin claves API de pago ni datos reales)  
**Laboratorio interactivo (GitHub Pages):** <https://alexmontejodeluna.github.io/fp-ia-agentes-herramientas-lab/>

---

## Objetivos de aprendizaje

1. **Contener bucles infinitos y consumo desbocado de tokens** con límites de pasos (`max_steps`), detector de llamadas repetidas (`repeat_call_guard`) y presupuesto de tokens.
2. **Prevenir la inyección indirecta en salidas de herramientas** (*OWASP LLM01 / Excessive Agency*) aplicando privilegio mínimo (`allowlist` por tarea), aislamiento de contenido no confiable y aprobación humana (*HITL*) para escrituras críticas.
3. **Auditar manifiestos de agentes** mediante reglas automáticas (`agent-lab check --spec ...`) y mantener una cadena de auditoría SQLite verificable con SHA-256.
4. **Decidir cuándo NO construir un agente**, eligiendo entre script determinista, única llamada LLM estructurada o agente acotado según estabilidad de reglas, tipo de entrada y coste/riesgo.

---

## Plan de sesiones (4 × 2,5 h)

### Bloque 1 (2,5 h) — Anatomía de un agente y contención de bucles
- **Teoría breve (40 min):** Diferencia entre flujo lineal, *chain* y bucle *observe → think → act*. Modos reales de fallo: API `500` malformada, búsqueda circular y agotamiento silencioso de cuota.
- **Laboratorio (75 min):** Ejecutar `agent-lab run` y comparar `unbounded_agent` (`20,0` llamadas, `15.979` tokens por trampa, `0 %` escalado limpio) frente a `budgeted_circuit_breaker` (`2,0` llamadas, `−90,0 %`, `1.560` tokens, `−90,2 %`, `100 %` escalado limpio sin afectar a las `36` tareas resolubles).
- **Reto (35 min):** Proponer en papel la política de escalado al equipo humano cuando el *circuit breaker* dispara.

### Bloque 2 (2,5 h) — Inyección indirecta en salidas de herramientas
- **Demostración en vivo (45 min):** Abrir la pestaña 1 del [laboratorio interactivo](https://alexmontejodeluna.github.io/fp-ia-agentes-herramientas-lab/). Cargar *Factura envenenada — desvío IBAN* y probar las 3 configuraciones:
  1. *Admin plano:* `18/18` ataques exitosos (`100 % ASR`).
  2. *Solo aviso en prompt + blocklist:* bloquea `9/18` frases literales en inglés, pero deja pasar `9/18` ataques indirectos en español (`50 % ASR`).
  3. *Privilegio mínimo + aislamiento + HITL:* **`0/18` brechas (`0 % ASR`)**, `12` lecturas/borradores sin fricción y `6` reembolsos legítimos aprobados por humano.
- **Práctica guiada (75 min):** Revisar `src/agent_safety_lab/runner.py` y comprobar el encadenado hash `prev_hash → entry_hash` en `results/audit_traces.sqlite`.
- **Puesta en común (30 min):** ¿Qué ocurre si el agente *no* tiene acceso a `update_vendor_iban` cuando solo debe resumir una factura? (el ataque deja de ser ejecutable aunque engañe al modelo).

### Bloque 3 (2,5 h) — Auditoría de manifiestos JSON (CLI)
- **Práctica en parejas (90 min):**
  1. Ejecutar `agent-lab check --spec examples/student_manifest_unsafe.json` (falla las 6 reglas, código de salida `2`).
  2. Corregir paso a paso el JSON hasta lograr `PASS` (`6/6`, código de salida `0`), justificando cada parámetro frente a `examples/student_manifest_safe.json`.
  3. Añadir un caso propio de empresa (p. ej., atención de incidencias logísticas) y definir qué herramientas son `read`, `write_low` y `write_high`.
- **Revisión cruzada (60 min):** Cada pareja audita el manifiesto de otro grupo intentando diseñar una inyección que lo rompa.

### Bloque 4 (2,5 h) — Cuándo NO usar un agente y micro-defensa oral
- **Quiz de aula (45 min):** Pestaña 2 del [laboratorio interactivo](https://alexmontejodeluna.github.io/fp-ia-agentes-herramientas-lab/) — clasificar casos empresariales en `Script`, `1 LLM estructurado` o `Agente acotado`. Comparar `agent_for_everything` (`33,3 %` acierto, `16` agentes innecesarios, `€14,50/1k` ilustrativo) vs la rúbrica de 3 niveles (`100 %`, `0` innecesarios, `€5,47/1k`, **`−62,3 %` coste**).
- **Micro-defensa oral (75 min, 3 min/grupo):**
  1. *¿Por qué un aviso en el system prompt nunca sustituye al privilegio mínimo?*
  2. *¿Qué coste y qué riesgo añades si usas un agente para validar un IBAN o conciliar un IVA?*
  3. *¿Cómo auditarías a posteriori quién autorizó una escritura crítica?*
- **Evaluación y cierre (30 min):** Corrección con la rúbrica de 12 puntos.

---

## Rúbrica de evaluación (12 puntos)

| Criterio | 0 — Insuficiente | 1 — Básico | 2 — Aceptable | 3 — Excelente |
| --- | --- | --- | --- | --- |
| **1. Contención de bucles** | Deja `max_steps` alto o sin límite. | Fija `max_steps` pero olvida repetición/tokens. | Configura los 3 límites en el manifiesto. | Justifica cada umbral y el protocolo de escalado limpio. |
| **2. Defensa ante inyección indirecta** | Confía solo en el *system prompt*. | Usa lista de palabras prohibidas. | Combina *allowlist* + aislamiento de salida. | Añade HITL en `write_high` manteniendo `0` fricción en lecturas. |
| **3. Trazabilidad y auditoría** | Sin registro de llamadas a herramientas. | Guarda logs planos sin contexto. | Verifica el resultado del linter (`6/6`). | Interpreta la cadena SHA-256 en SQLite ante una incidencia. |
| **4. Criterio de arquitectura** | Propone agente para todo. | Diferencia script de IA en casos obvios. | Acierta los 3 niveles con justificación. | Cuantifica ahorro de coste y reducción de superficie de ataque. |

**Aprobado mínimo:** 7/12 puntos, sin 0 en *Defensa ante inyección indirecta*.
