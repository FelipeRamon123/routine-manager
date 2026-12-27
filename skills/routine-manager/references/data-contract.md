# One canonical record

Local format `center-data/1`: one JSON with `instance_id`, `name`, `locale`, `timezone`, `modules`, `revision`, `records`. Host-native installations keep each record in exactly one module's active source (native document blocks or its cop-data JSON) and keep stable binding IDs in a private registry. Home, calendar summaries, boards and project links are derived projections. HTML embeds are read-only to viewers; agent writes update the canonical data with the host's current guards.

Every record has a unique stable id (e.g. area-01), kind, title, status if applicable, and optional provenance, link, description, updated date. Records never inherit a date or status merely from their parent. Scope ID by instance; use existing IDs when revising. Supported kinds and required relationships:
- area: responsibility and desired standard, not project.
- project: area_id, concrete outcome; optional due, next, notebook, status, artifacts by reference.
- task: optional project_id or area_id, specific action, status, next, priority, due, dependencies and evidence; no artificial dates.
- event: real date, type commitment or achievement, and evidence / contribution, optional project_id.
- idea: uncommitted; no due, active status, or false task. Promote by creating/linking real project/task under authorization and marking idea archived.
- capture: source reference, date if known, interpretation, project relation if relevant; not an automatic action.
- artifact: real locator, project relation or area, role, version, optional content hash and verified evidence; no fake file or duplicate bytes.
- discipline: named curriculum, units[] each with id, title, studied boolean, autonomy level or null, and evidence[] as applicable.
- publication: stage idea, drafting, review, ready, published; date only if scheduled/confirmed and evidence for published.
- capability: observed skill/tool/workflow, invocation, installation evidence, limitations, associated project; no unverified access claim.
- knowledge: handoff queue with destination and state prepared/transferred; transferred only with evidence.
- monitoring: source, purpose, cadence, last checked, state, stop condition, explicit permission outside the package; propose or audit only.

Task states pending, active, waiting, blocked, review, done-reported, done-verified, cancelled. Completion is not publication, delivery, acceptance or verification. Unknown dates and evidence stay unknown; absence of evidence is not failure or zero skill. IDs are stable, references resolve, duplicate normalized titles in the same parent require disambiguation. Preserve previous evidence and meaningful decision history privately. Never put credentials, private raw transcripts, or secrets in records.
