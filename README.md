# ProyectoSalud - Entregable 1 (FHIR-lite)

Arquitectura base escalable para plataforma de salud interoperable con:
- Backend `FastAPI + PostgreSQL(Render)`
- Frontend `Streamlit + Plotly`
- Seguridad `Doble API Key + Roles`
- Cifrado de datos sensibles (`Fernet`)
- Paginacion (`limit`, `offset`)
- Rate limiting anti-DoS (429)

## Estructura

- `backend/`: API REST FHIR-lite
- `frontend/`: dashboard medico
- `docs/`: Scrum, arquitectura y graficos
- `postman_collection.json`: pruebas de interoperabilidad

## 1) Backend local

```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
copy ..\.env.example .env
uvicorn app.main:app --reload --port 8000
```

## 2) Frontend local

```bash
cd frontend
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
streamlit run app.py
```

## Variables de entorno

Configura `backend/.env` con tus credenciales de Render y llaves:

```env
DATABASE_URL=postgresql://adminuser:***@dpg-xxxx.oregon-postgres.render.com/fihrdb
ACCESS_KEYS=entrada-clinica-1
ADMIN_PERMISSION_KEY=admin-key-segura
MEDICO_PERMISSION_KEY=medico-key-segura
PACIENTE_PERMISSION_KEY=paciente-key-segura
ENCRYPTION_KEY=<FERNET_BASE64_KEY>
RATE_LIMIT_PER_MINUTE=120
CORS_ORIGINS=*
```

Generar llave Fernet:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

## Headers requeridos

- `X-Access-Key`: llave de acceso general
- `X-Permission-Key`: llave de rol (`admin`, `medico`, `paciente`)
- `X-Patient-Id`: obligatorio solo si rol paciente

## Endpoints

- `GET /health`
- `POST /fhir/Patient`
- `GET /fhir/Patient?limit=10&offset=0`
- `GET /fhir/Patient/{id}`
- `DELETE /fhir/Patient/{id}` (solo admin)
- `POST /fhir/Observation`
- `GET /fhir/Observation?patient_id=1&limit=20&offset=0`

## Reglas de rol

- `admin`: CRUD completo
- `medico`: crear/leer, sin delete de paciente
- `paciente`: solo lectura de sus propios datos

## Despliegue Render

### Backend (Web Service)
- Runtime: Python
- Build command: `pip install -r backend/requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Root directory: `backend`

### Frontend (Web Service)
- Runtime: Python
- Build command: `pip install -r frontend/requirements.txt`
- Start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
- Root directory: `frontend`

## Seguridad importante

Como compartiste credenciales de BD en texto, se recomienda rotar password en Render despues de validar despliegue.
