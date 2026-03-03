# Diagrama de Base de Datos (ERD)

```mermaid
erDiagram
    PERMISSION_KEYS {
        int id PK
        string label UK
        string role
        string key_hash UK
        boolean is_active
        datetime created_at
    }

    PATIENTS {
        int id PK
        string given_name
        string family_name
        string gender
        date birth_date
        text identification_doc_encrypted
        text medical_summary_encrypted
        datetime created_at
    }

    OBSERVATIONS {
        int id PK
        int patient_id FK
        string code
        float value
        string unit
        datetime effective_datetime
        string status
    }

    PATIENTS ||--o{ OBSERVATIONS : "has many"
```
