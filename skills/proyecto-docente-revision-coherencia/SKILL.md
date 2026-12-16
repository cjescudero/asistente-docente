---
name: proyecto-docente-revision-coherencia
description: "Revisar cambios en fuentes, wiki, apuntes, prácticas, rúbricas, bancos y cuestionarios. Usar ante «He cambiado los apuntes», «¿Qué ha quedado desactualizado?» y al preparar o reutilizar materiales del curso. Check course consistency after new, moved, changed or missing files. “Which assignments are affected by the new slides?” “Does this quiz still match the syllabus?” Skip standalone edits."
---

# Proyecto docente: revisión de coherencia

Habla en el idioma del docente. Trabaja durante el uso del curso, sin automatizaciones. Si el encargo tiene varias skills, comparte una comprobación y un cierre. Omite esta revisión para dudas generales, mostrar una vista o trabajar con adjuntos independientes.

## Comprobar y avisar

1. Lee las instrucciones y configuración del curso. Al primer uso de la sesión ejecuta desde el plugin `python scripts/docencia.py coherence-check RUTA`. Solo contrasta metadatos. Antes de reutilizar documentos, limita la comprobación a `--scope "ruta/relativa"` y sus dependencias. Reutiliza lo ya comprobado si sigue vigente. Si prevés demora incluso en este primer paso, avisa antes de empezar.
2. **Siempre que detectes cambios, avisa al profesor antes de procesarlos.** Agrupa el aviso en una frase. Indica cantidad, qué ha cambiado y qué estás comprobando. Distingue indicios de hechos, primer inventario de altas y ausencias de bajas. Si aparece `warn_before_processing` o prevés espera, adviértelo y explica el motivo. Si hay muchos, prioriza el encargo, indica qué queda pendiente y comunica avances útiles. No esperes respuesta para una comprobación ya autorizada. Sin novedades ni demora, evita el parte rutinario.
3. Profundiza solo en lo necesario. Usa `--sync` con escritura autorizada en gestión y `--details` solo para evidencias concretas, preferentemente con `--scope`. En ayuda y consulta trabaja en modo de solo lectura. Evita volcar inventarios al chat, releer documentación intacta o resumir el curso entero. [Comandos](../../docs/COHERENCIA.md#comprobaciones-del-agente) y [alternativas sin Python](../../docs/COHERENCIA.md#sin-herramientas-o-con-conflictos).

## Decidir y cerrar

- Parte de `index.md` del mapa. Verifica los pasajes afectados en originales admisibles. Contrasta con la síntesis previa, actividades y preguntas relacionadas. Una huella o un concepto compartido solo sugieren revisión. Para confirmar un conflicto, cita ambos pasajes, vigencia y consecuencia. Protege ediciones manuales. Respeta exclusiones, incluso por enlaces. No abras posibles listas de notas ni registres datos de alumnos. [Criterios](../../docs/COHERENCIA.md#qué-contrastar).
- Antes de corregir, comprueba los [documentos de la convocatoria](../../docs/CONVOCATORIAS.md) y bancos congelados. Conserva notas y modelos utilizados. Ante dudas relevantes, pregunta y suspende solo la parte afectada.
- Comunica efectos y pendientes brevemente. Con permiso, [registra](../../docs/COHERENCIA.md#registrar-la-revisión) resultados, versiones y dependencias verificadas. Al primer uso semanal y ante cambios, comprueba cobertura. Solicita permiso para actualizar la wiki y termina la actualización con [lint](../../docs/MAPA-DOCENTE.md#lint-final). Respeta su modalidad de mejora. Al primer uso de un mes posterior ofrece una revisión general una sola vez.
- Al orientar, usa [la ayuda](../proyecto-docente-ayuda/SKILL.md) una vez. Si otra skill inició la revisión, devuélvele los hallazgos sin volver a invocarla.
