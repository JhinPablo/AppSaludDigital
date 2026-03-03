import datetime as dt

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(page_title="ProyectoSalud Dashboard", layout="wide")
st.title("Dashboard de Gestion Clinica")

backend_url = st.sidebar.text_input("Backend URL", value="http://localhost:8000")
access_key = st.sidebar.text_input("X-Access-Key", type="password")
permission_key = st.sidebar.text_input("X-Permission-Key", type="password")
patient_scope = st.sidebar.text_input("X-Patient-Id (si eres paciente)", value="")

headers = {
    "X-Access-Key": access_key,
    "X-Permission-Key": permission_key,
}
if patient_scope.strip():
    headers["X-Patient-Id"] = patient_scope.strip()


OUTLIER_RULES = {
    "temperature": lambda v: v < 30 or v > 45,
    "heart_rate": lambda v: v < 25 or v > 230,
    "spo2": lambda v: v < 50 or v > 100,
    "weight": lambda v: v < 20 or v > 300,
}

OBSERVATION_UNITS = {
    "heart_rate": ["bpm"],
    "spo2": ["%"],
    "temperature": ["C"],
    "weight": ["kg"],
}


def api_get(path: str, params: dict | None = None):
    return requests.get(f"{backend_url}{path}", headers=headers, params=params, timeout=20)


def api_post(path: str, payload: dict):
    return requests.post(f"{backend_url}{path}", headers=headers, json=payload, timeout=20)


def show_response(resp: requests.Response):
    if 200 <= resp.status_code < 300:
        st.success(f"OK {resp.status_code}")
    else:
        st.error(f"Error {resp.status_code}: {resp.text}")


with st.expander("Crear paciente"):
    with st.form("create_patient"):
        given_name = st.text_input("Nombre")
        family_name = st.text_input("Apellido")
        gender = st.selectbox("Genero", ["male", "female", "other", "unknown"])
        birth_date = st.date_input("Fecha de nacimiento", value=dt.date(1990, 1, 1))
        identification_doc = st.text_input("Documento")
        medical_summary = st.text_area("Resumen medico")
        submit_patient = st.form_submit_button("Guardar paciente")

    if submit_patient:
        payload = {
            "given_name": given_name,
            "family_name": family_name,
            "gender": gender,
            "birth_date": birth_date.isoformat(),
            "identification_doc": identification_doc,
            "medical_summary": medical_summary,
        }
        resp = api_post("/fhir/Patient", payload)
        show_response(resp)
        if resp.ok:
            st.json(resp.json())

with st.expander("Buscar paciente por identificador"):
    patient_identifier = st.text_input("Documento del paciente (exacto)", value="")
    if st.button("Buscar paciente por documento"):
        if not patient_identifier.strip():
            st.warning("Ingresa un identificador para buscar")
        else:
            resp = api_get(f"/fhir/Patient/identifier/{patient_identifier.strip()}")
            show_response(resp)
            if resp.ok:
                st.json(resp.json())

with st.expander("Crear observacion"):
    with st.form("create_obs"):
        patient_id = st.number_input("Patient ID", min_value=1, step=1)
        code = st.selectbox("Codigo", ["heart_rate", "spo2", "temperature", "weight"])
        value = st.number_input("Valor", value=0.0)
        unit = st.selectbox("Unidad", OBSERVATION_UNITS[code])
        submit_obs = st.form_submit_button("Guardar observacion")

    if submit_obs:
        payload = {
            "patient_id": int(patient_id),
            "code": code,
            "value": float(value),
            "unit": unit,
        }
        resp = api_post("/fhir/Observation", payload)
        show_response(resp)
        if resp.ok:
            st.json(resp.json())

st.subheader("Tendencia de signos vitales")
col1, col2, col3 = st.columns(3)
with col1:
    query_patient_id = st.number_input("Paciente a consultar", min_value=1, step=1, key="q_patient")
with col2:
    limit = st.slider("Limit", min_value=1, max_value=100, value=50)
with col3:
    offset = st.number_input("Offset", min_value=0, value=0)

if st.button("Consultar observaciones"):
    resp = api_get("/fhir/Observation", params={"patient_id": int(query_patient_id), "limit": limit, "offset": int(offset)})
    show_response(resp)
    if resp.ok:
        data = resp.json()
        if not data:
            st.info("Sin datos para mostrar")
        else:
            rows = []
            for item in data:
                code = item["code"]["text"]
                value = item["valueQuantity"]["value"]
                outlier = OUTLIER_RULES.get(code, lambda _: False)(value)
                rows.append(
                    {
                        "id": item["id"],
                        "code": code,
                        "value": value,
                        "unit": item["valueQuantity"]["unit"],
                        "effectiveDateTime": item["effectiveDateTime"],
                        "outlier": outlier,
                    }
                )

            df = pd.DataFrame(rows)
            df["effectiveDateTime"] = pd.to_datetime(df["effectiveDateTime"])
            fig = px.line(df.sort_values("effectiveDateTime"), x="effectiveDateTime", y="value", color="code", markers=True)
            st.plotly_chart(fig, use_container_width=True)

            def style_outlier(row):
                if row["outlier"]:
                    return ["background-color: #ffb3b3"] * len(row)
                return [""] * len(row)

            st.dataframe(df.style.apply(style_outlier, axis=1), use_container_width=True)
