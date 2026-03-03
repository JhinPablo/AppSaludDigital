from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_role, get_patient_scope_id, pagination_limit, pagination_offset
from app.core.security import Role, enforce_role
from app.db.session import get_db
from app.models.patient import Patient
from app.schemas.fhir import PatientCreate, PatientFHIRResponse
from app.services.crypto import decrypt_text, encrypt_text

router = APIRouter(prefix="/fhir/Patient", tags=["Patient"])


def to_fhir(patient: Patient) -> PatientFHIRResponse:
    return PatientFHIRResponse(
        id=patient.id,
        identifier=decrypt_text(patient.identification_doc_encrypted),
        name=[{"given": [patient.given_name], "family": patient.family_name}],
        gender=patient.gender,
        birthDate=patient.birth_date,
        medicalSummary=decrypt_text(patient.medical_summary_encrypted),
    )


def find_patient_by_identifier(db: Session, identifier: str) -> Patient | None:
    normalized = identifier.strip()
    if not normalized:
        return None

    # Current model stores identifier encrypted with Fernet (non-deterministic),
    # so lookup requires decrypting candidate rows.
    candidates = db.execute(select(Patient).order_by(Patient.id)).scalars().all()
    for patient in candidates:
        if decrypt_text(patient.identification_doc_encrypted) == normalized:
            return patient
    return None


@router.post("", response_model=PatientFHIRResponse, status_code=201)
def create_patient(
    payload: PatientCreate,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role),
):
    enforce_role(role, {Role.ADMIN, Role.MEDICO})

    patient = Patient(
        given_name=payload.given_name,
        family_name=payload.family_name,
        gender=payload.gender,
        birth_date=payload.birth_date,
        identification_doc_encrypted=encrypt_text(payload.identification_doc),
        medical_summary_encrypted=encrypt_text(payload.medical_summary),
        created_at=datetime.utcnow(),
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return to_fhir(patient)


@router.get("", response_model=list[PatientFHIRResponse])
def list_patients(
    limit: int = Depends(pagination_limit),
    offset: int = Depends(pagination_offset),
    identifier: str | None = Query(default=None, description="Exact patient identifier (document)"),
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role),
    patient_scope_id: int | None = Depends(get_patient_scope_id),
):
    if role in {Role.ADMIN, Role.MEDICO}:
        if identifier:
            patient = find_patient_by_identifier(db, identifier)
            return [to_fhir(patient)] if patient else []

        stmt = select(Patient).order_by(Patient.id).limit(limit).offset(offset)
        patients = db.execute(stmt).scalars().all()
        return [to_fhir(item) for item in patients]

    stmt = select(Patient).where(Patient.id == patient_scope_id)
    patient = db.execute(stmt).scalar_one_or_none()
    if not patient:
        return []

    if identifier and decrypt_text(patient.identification_doc_encrypted) != identifier.strip():
        return []

    return [to_fhir(patient)]


@router.get("/identifier/{identifier}", response_model=PatientFHIRResponse)
def get_patient_by_identifier(
    identifier: str,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role),
    patient_scope_id: int | None = Depends(get_patient_scope_id),
):
    patient = find_patient_by_identifier(db, identifier)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    if role == Role.PACIENTE and patient_scope_id != patient.id:
        raise HTTPException(status_code=403, detail="Patients can only read own data")

    return to_fhir(patient)


@router.get("/{patient_id}", response_model=PatientFHIRResponse)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role),
    patient_scope_id: int | None = Depends(get_patient_scope_id),
):
    stmt = select(Patient).where(Patient.id == patient_id)
    patient = db.execute(stmt).scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    if role == Role.PACIENTE and patient_scope_id != patient_id:
        raise HTTPException(status_code=403, detail="Patients can only read own data")

    return to_fhir(patient)


@router.delete("/{patient_id}", status_code=204)
def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role),
):
    enforce_role(role, {Role.ADMIN})

    stmt = select(Patient).where(Patient.id == patient_id)
    patient = db.execute(stmt).scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    db.delete(patient)
    db.commit()
    return None
