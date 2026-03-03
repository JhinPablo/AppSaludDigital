# Arquitectura Base Escalable

```mermaid
flowchart LR
    U[Medico/Admin/Paciente] -->|X-Access-Key + X-Permission-Key| FE[Streamlit / Postman]
    FE --> API[FastAPI FHIR-lite]
    API --> SEC[RBAC + Rate limit]
    API --> ENC[Cifrado Fernet]
    API --> DB[(PostgreSQL Render)]
```

## Decisiones tecnicas
- FastAPI por tipado y velocidad de desarrollo.
- SQLAlchemy para portabilidad y escalamiento.
- Cifrado simetrico Fernet para campos sensibles.
- Doble API Key para separar autenticacion de autorizacion.
- Estructura FHIR-lite para interoperabilidad incremental.

## Escalamiento siguiente fase
- Migrar API keys a JWT + refresh y trazabilidad completa.
- Agregar cola de eventos para ingestar wearables en streaming.
- Entrenar modelo de riesgo de insuficiencia cardiaca y servir endpoint predictivo.
