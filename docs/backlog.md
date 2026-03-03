# Product Backlog (Entregable 1)

## Epica 1 - Plataforma interoperable
- US-01: Como medico quiero registrar pacientes FHIR-lite para mantener historiales estructurados.
- US-02: Como medico quiero registrar observaciones clinicas para seguimiento temporal.
- US-03: Como admin quiero controlar roles por API keys para seguridad de acceso.
- US-04: Como paciente quiero consultar solo mis datos para privacidad.
- US-05: Como sistema quiero paginar respuestas para escalar a miles de registros.
- US-06: Como organizacion quiero cifrar datos sensibles para reducir impacto de brechas.
- US-07: Como operador quiero limitar trafico por minuto para mitigar DoS.

## Criterios de aceptacion clave
- Todas las historias cumplen formato FHIR-lite pactado.
- `DELETE /fhir/Patient/{id}` responde 403 para medico.
- Consultas masivas usan `limit` y `offset`.
- Campos sensibles nunca quedan en texto plano en PostgreSQL.
- Si se supera limite de peticiones, API responde 429.
