# Diagrama de Arquitectura

```mermaid
flowchart LR
    U[Usuario: Admin/Medico/Paciente] -->|X-Access-Key + X-Permission-Key| FE[Frontend Streamlit]
    U -->|REST Calls| PM[Postman / Cliente API]

    FE --> API[FastAPI Backend]
    PM --> API

    API --> AUTH[Middleware Seguridad\n- Validacion Access Key\n- Resolucion Role\n- Rate Limit]
    API --> FHIR[Endpoints FHIR-lite\nPatient / Observation]
    FHIR --> ENC[Servicio de Cifrado\nFernet]
    FHIR --> ORM[SQLAlchemy ORM]

    ORM --> DB[(PostgreSQL Render fihrdb)]

    DB --> T1[(patients)]
    DB --> T2[(observations)]
    DB --> T3[(permission_keys)]
```
