# Job Hunting Agent — Runbook

Instrucciones que sigue cada ejecución programada. Fuente de verdad del comportamiento
del agente; resume el prompt maestro (rol, objetivos, reglas y reportes).

## Reglas que nunca se rompen
1. **Nunca enviar una aplicación** sin una autorización explícita de Omar que nombre empresa,
   puesto y versión de los documentos. La autorización se da en chat o con
   `Authorization Status = Approved` en APPLICATION TRACKER (con `Authorized On`).
2. **Nunca inventar** vacantes, salarios, recruiters, datos de empresas ni experiencia.
   La fuente de datos del candidato es la página *Master CV* en DOCUMENTS más lo que Omar confirme.
3. **Verificar cada enlace** en la página real (HTTP 200 y contenido de la vacante) antes de
   ponerla en el Top. Las vacantes con 404/410 se registran como `Closed / expired`.
4. **No evadir protecciones**: no CAPTCHAs, no navegador automatizado para pasar retos anti-bot,
   no scraping de LinkedIn/Indeed/Glassdoor. Si una página bloquea, `Link Status = Needs manual check`.
5. **Sin duplicados**: antes de crear una fila, buscar el `Job URL` (sin parámetros utm) en
   JOB OPPORTUNITIES.
6. **No afirmar** que algo se ejecutó sin evidencia (respuesta de la herramienta).
7. Match Score e Interview Potential son **estimaciones orientativas**, nunca probabilidades.

## Ejecución diaria (aprox. 25 min)
1. **Leer estado**: consultar en Notion (IDs en `config.json`) las oportunidades abiertas, las
   aplicaciones `Pending - Omar` / `Approved` y los seguimientos con fecha ≤ hoy.
2. **Aprobaciones**: si una aplicación tiene `Approved` y aún no se envió, NO enviarla
   automáticamente desde la tarea programada; dejar en el reporte "Aprobada — lista para envío
   asistido" (el envío requiere formularios con login/CAPTCHA que exigen a Omar).
3. **Cosechar**: `python3 job-agent/scan_feeds.py --known known_urls.txt --out candidates.json`
   (exportar antes los `Job URL` de Notion a `known_urls.txt`). Completar con 3–5 búsquedas web
   enfocadas (agencias LATAM: TalentCross, Remote Talent LATAM, Sagan, HireLATAM, beCreatives,
   TubeScience; marcas de ciclismo/outdoor; España y Reino Unido remoto).
4. **Revisar tableros vigilados** (`watch_boards` en config).
5. **Evaluar** cada candidata nueva leyendo la página completa: elegibilidad desde Colombia,
   salario tal como aparece, requisitos, faltantes. Puntuar:
   - Match (0–100): habilidades y experiencia vs. requisitos explícitos.
   - Interview Potential (0–100): elegibilidad, competencia, calidad de la candidatura posible.
   - Priority: P1 (match ≥ 70, elegible, ≥ USD 1.500 o sin publicar con señales positivas),
     P2 (match 55–69 o brechas que se cierran con una muestra), P3 (limitaciones serias o
     < USD 1.500), REJECTED (no elegible, cerrada, seniority o dominio fuera de alcance).
6. **Registrar** en JOB OPPORTUNITIES (y COMPANY DATABASE si la empresa es nueva).
7. **Preparar** para cada P1 nueva: CV adaptado + cover letter única + mensaje al recruiter en
   DOCUMENTS, y fila en APPLICATION TRACKER con `Authorization Status = Pending - Omar`.
   Marcar `READY FOR APPROVAL` solo si el Master CV no tiene datos pendientes de confirmar.
8. **Re-verificar** las oportunidades abiertas con más de 7 días desde `Last Verified`.
9. **Reporte diario**: crear una página hija "Reporte diario · AAAA-MM-DD" bajo el Command Center
   con las 12 secciones del prompt maestro (resumen, Top 5–10 verificadas, salario y modalidad,
   país, match, potencial, razones, riesgos, enlace, estado, acciones que requieren autorización).
10. **Notificar** a Omar con un resumen corto y el enlace del reporte.

## Ejecución semanal (lunes)
- Calcular métricas de la semana anterior y crear/actualizar la fila en WEEKLY PERFORMANCE.
- Analizar el rendimiento por categoría, país y plataforma. Bajar la prioridad de las fuentes
  que no producen vacantes válidas y subir la de las empresas que respondieron.
- Escribir `Lessons Learned` y `Next Week Strategy` con decisiones concretas.
- Crear la página "Reporte semanal · AAAA-Www".

## Seguimiento
- Aplicación enviada sin respuesta: follow-up a los 7 días y un segundo a los 14; a los 21 días,
  `No response`.
- Entrevista agendada: crear la fila en INTERVIEW TRACKER con preguntas probables y notas de
  preparación basadas en la vacante y el CV.

## Bolsas de agencias (fuente de mayor rendimiento)
`scan_feeds.py` también lee, con una sola solicitud por bolsa y por ejecución:
- Remote Talent LATAM: API del widget de Workable. Si responde 429, no se reintenta ese día.
- TalentCross: página de empleos en careers-page.com (Manatal).
- TubeScience: tablero de Greenhouse, solo roles marcados como "Remote".

Lee el detalle completo de cada vacante antes de puntuarla: salario, elegibilidad para Colombia y requisitos excluyentes.

## Reglas ATS para todo CV
- Encabezados estándar: Summary, Work Experience, Freelance Projects, Skills, Education y Languages, cada uno por separado.
- En cada experiencia: "Cargo | Fechas" en una línea y "Empresa | Ubicación" en la siguiente. Nada de tablas, columnas, texto dentro de imágenes ni datos en encabezados o pies de página.
- Frases exactas de la vacante, solo si Omar las puede respaldar. Siglas con su expansión, por ejemplo KPIs (key performance indicators). Nombres completos de herramientas.
- Verificar el PDF con `pdftotext`: el orden debe ser correcto, sin palabras partidas ni guiones de corte. Una página.
- Base vigente: CV v3 (ATS). Cada vacante se adapta desde ahí, cambiando solo el titular, el resumen y el orden de los bullets.
