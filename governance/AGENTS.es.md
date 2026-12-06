# Plantilla Constitucional `AGENTS.md` — Gobernanza Humano–IA en Producción
> **Basada en el Capítulo 4 (*El Día que la Máquina Fabricó Señal*) y Capítulo 10 de *La IA Construye, el Humano Decide*, por Mario A. Torres Cruz.**
> Copia este archivo en la raíz de tu repositorio (`AGENTS.md` o `CLAUDE.md`) para gobernar agentes de código (Cursor, Claude Code, Antigravity, Copilot).

## 1. Pacto de Separación de Poderes (No Negociable)
> **La Inteligencia Artificial construye y diagnostica; pero nunca decide sin auditoría humana del porqué.**

- **Prohibición de autonomía en producción:** Ningún agente de IA tiene permiso para cambiar variables de entorno de modo sombra (`MODEL_MODE=shadow`) a decisión autónoma (`learned`) ni alterar políticas de dimensionamiento de capital (`STAKE_MODE`) sin autorización explícita del operador humano.
- **Prohibición de constantes fantasma (*Silent Feature Fabrication*):** Si una variable, columna o endpoint no existe o devuelve `NULL`, el agente tiene **estrictamente prohibido** rellenar el vector con constantes plausibles o *fallbacks* silenciosos para que el código compile. Debe detenerse, reportar el dato faltante y fallar de forma ruidosa.

## 2. Estándar Forense para Reportar Resultados y Backtests
- **Cero cifras sin contexto:** Todo backtest o evaluación debe reportar obligatoriamente:
  1. Tamaño de muestra (`N` de operaciones y `M` de eventos independientes).
  2. Ventana temporal exacta y régimen operativo.
  3. Intervalo de confianza al 95% calculado mediante **bootstrap por bloques de evento** (jamás asumiendo independencia entre filas del mismo evento).
  4. Ganancia de información de Claude Shannon (`ΔLogLoss`) contra la probabilidad implícita sin comisión del mercado (`p_devig`).
- **Grupo de control obligatorio:** Ninguna regla se promueve a producción evaluando únicamente los casos aprobados; debe contrastarse contra la tabla de rechazados (`rejected_picks`) y el grupo de control aleatorio (`control_picks`).

## 3. Higiene de Base de Datos en Vivo
- **Auditorías en estricto modo solo lectura (`mode=ro`):** Todo script de análisis o backtest sobre la base de datos de producción debe abrir la conexión con URI de solo lectura (`file:database.db?mode=ro`) y `timeout=5` para jamás bloquear el colector en tiempo real.
- **Prohibición de *Full Table Scans* interactivos** sobre tablas históricas crudas de varios gigabytes; utilizar siempre índices compuestos o tablas de resumen por evento.
