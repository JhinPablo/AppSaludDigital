from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_role, get_patient_scope_id, pagination_limit, pagination_offset
from app.core.security import Role, enforce_role
from app.db.session import get_db
from app.models.observation import Observation
from app.models.patient import Patient
from app.schemas.fhir import ObservationCreate, ObservationFHIRResponse

router = APIRouter(prefix="/fhir/Observation", tags=["Observation"])


def to_fhir(observation: Observation) -> ObservationFHIRResponse:
    return ObservationFHIRResponse(
        id=observation.id,
        status=observation.status,
        code={"text": observation.code},
        subject={"reference": f"Patient/{observation.patient_id}"},
        effectiveDateTime=observation.effective_datetime,
        valueQuantity={"value": observation.value, "unit": observation.unit},
    )


@router.post("", response_model=ObservationFHIRResponse, status_code=201)
def create_observation(
    payload: ObservationCreate,
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role),
):
    enforce_role(role, {Role.ADMIN, Role.MEDICO})

    exists = db.execute(select(Patient.id).where(Patient.id == payload.patient_id)).scalar_one_or_none()
    if not exists:
        raise HTTPException(status_code=404, detail="Patient not found")

    item = Observation(
        patient_id=payload.patient_id,
        code=payload.code,
        value=payload.value,
        unit=payload.unit,
        effective_datetime=payload.effective_datetime or datetime.utcnow(),
        status="final",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return to_fhir(item)


@router.get("", response_model=list[ObservationFHIRResponse])
def list_observations(
    patient_id: int = Query(..., ge=1),
    limit: int = Depends(pagination_limit),
    offset: int = Depends(pagination_offset),
    db: Session = Depends(get_db),
    role: Role = Depends(get_current_role),
    patient_scope_id: int | None = Depends(get_patient_scope_id),
):
    if role == Role.PACIENTE and patient_scope_id != patient_id:
        raise HTTPException(status_code=403, detail="Patients can only read own data")

    stmt = (
        select(Observation)
        .where(Observation.patient_id == patient_id)
        .order_by(Observation.effective_datetime.desc())
        .limit(limit)
        .offset(offset)
    )
    items = db.execute(stmt).scalars().all()
    return [to_fhir(item) for item in items]
