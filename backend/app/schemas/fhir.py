from datetime import date, datetime

from pydantic import BaseModel, Field


class PatientCreate(BaseModel):
    given_name: str = Field(..., min_length=2, max_length=100)
    family_name: str = Field(..., min_length=2, max_length=100)
    gender: str
    birth_date: date
    identification_doc: str
    medical_summary: str


class PatientFHIRResponse(BaseModel):
    resourceType: str = "Patient"
    id: int
    identifier: str
    name: list[dict]
    gender: str
    birthDate: date
    medicalSummary: str


class PatientClinicalResponse(BaseModel):
    resourceType: str = "Patient"
    id: int
    gender: str
    medicalSummary: str


class ObservationCreate(BaseModel):
    patient_id: int
    code: str = Field(..., min_length=2, max_length=40)
    value: float
    unit: str = Field(..., min_length=1, max_length=20)
    effective_datetime: datetime | None = None


class ObservationFHIRResponse(BaseModel):
    resourceType: str = "Observation"
    id: int
    status: str
    code: dict
    subject: dict
    effectiveDateTime: datetime
    valueQuantity: dict
