# Job Hunting Agent

Agente de búsqueda de empleo remoto para un perfil de creación de contenido, edición de video y
social media, con base en Colombia. Meta: ingresos ≥ USD 1.500/mes.

## Arquitectura
| Pieza | Qué hace |
| --- | --- |
| Claude (tareas programadas en Claude Code en la nube) | Razonamiento: evalúa, puntúa, redacta, reporta |
| Notion — JOB HUNTING COMMAND CENTER | Base de datos operativa: 6 bases relacionadas + dashboard + reportes |
| `scan_feeds.py` | Cosecha diaria de feeds públicos (Remotive, Remote OK, We Work Remotely, Working Nomads) con verificación HTTP y deduplicación |
| `config.json` | IDs de Notion, palabras clave, tableros vigilados |
| `RUNBOOK.md` | Procedimiento diario y semanal que siguen las tareas programadas |
| Entorno cloud "Job Hunting Agent" | Red con acceso a los portales de empleo permitidos |

## Límites conocidos (no son fallos)
- **Envío de aplicaciones**: la mayoría de formularios exige login, SSO o CAPTCHA. El agente
  prepara todo y deja la aplicación `READY FOR APPROVAL`; el envío requiere a Omar.
- **LinkedIn, Indeed, Glassdoor y FlexJobs**: sus términos prohíben la lectura automatizada y
  exigen login. El agente no los raspa; usa búsquedas web y sugiere búsquedas guardadas con
  alertas por correo.
- **Himalayas** (y a veces otros) bloquean con reto anti-bot: se marcan `Needs manual check`.
- Las tareas programadas corren sin que la conversación esté abierta, pero solo pueden usar los
  conectores guardados en la tarea (Notion).
