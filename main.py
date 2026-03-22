from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(title="Medical Appointment System API")


# =========================
# Pydantic Models
# =========================
class Patient(BaseModel):
    id: int = Field(..., gt=0)
    name: str = Field(..., min_length=2, max_length=50)
    age: int = Field(..., gt=0, lt=120)
    gender: str = Field(..., min_length=3, max_length=10)
    phone: str = Field(..., min_length=10, max_length=15)


class Doctor(BaseModel):
    id: int = Field(..., gt=0)
    name: str = Field(..., min_length=2, max_length=50)
    specialization: str = Field(..., min_length=3, max_length=50)
    experience: int = Field(..., ge=0, le=50)


class Appointment(BaseModel):
    id: int = Field(..., gt=0)
    patient_id: int = Field(..., gt=0)
    doctor_id: int = Field(..., gt=0)
    date: str
    time: str
    status: str = Field(..., min_length=3, max_length=20)


# =========================
# Sample Data
# =========================
patients = [
    {"id": 1, "name": "Rahul", "age": 22, "gender": "Male", "phone": "9876543210"},
    {"id": 2, "name": "Sneha", "age": 25, "gender": "Female", "phone": "9876501234"},
    {"id": 3, "name": "Arjun", "age": 30, "gender": "Male", "phone": "9876511111"},
]

doctors = [
    {"id": 1, "name": "Dr. Sharma", "specialization": "Cardiologist", "experience": 10},
    {"id": 2, "name": "Dr. Reddy", "specialization": "Dermatologist", "experience": 7},
    {"id": 3, "name": "Dr. Khan", "specialization": "Neurologist", "experience": 12},
]

appointments = [
    {"id": 1, "patient_id": 1, "doctor_id": 2, "date": "2026-03-25", "time": "10:00 AM", "status": "Booked"},
    {"id": 2, "patient_id": 2, "doctor_id": 1, "date": "2026-03-26", "time": "11:00 AM", "status": "Completed"},
]


# =========================
# Helper Functions
# =========================
def find_patient_by_id(patient_id: int):
    for patient in patients:
        if patient["id"] == patient_id:
            return patient
    return None


def find_doctor_by_id(doctor_id: int):
    for doctor in doctors:
        if doctor["id"] == doctor_id:
            return doctor
    return None


def find_appointment_by_id(appointment_id: int):
    for appointment in appointments:
        if appointment["id"] == appointment_id:
            return appointment
    return None


def paginate_data(data: list, page: int, limit: int):
    start = (page - 1) * limit
    end = start + limit
    return data[start:end]


def doctor_is_available(doctor_id: int, date: str, time: str):
    for appointment in appointments:
        if (
            appointment["doctor_id"] == doctor_id
            and appointment["date"] == date
            and appointment["time"] == time
            and appointment["status"].lower() == "booked"
        ):
            return False
    return True


# =========================
# 1. Home Endpoint
# =========================
@app.get("/")
def home():
    return {"message": "Medical Appointment System API is running"}


# =========================
# 2. Get All Patients
# Search + Sorting + Pagination
# =========================
@app.get("/patients")
def get_patients(
    search: Optional[str] = None,
    sort_by: Optional[str] = Query(None, pattern="^(name|age)$"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
):
    result = patients.copy()

    if search:
        result = [p for p in result if search.lower() in p["name"].lower()]

    if sort_by:
        reverse_order = order == "desc"
        result = sorted(result, key=lambda x: x[sort_by], reverse=reverse_order)

    paginated_result = paginate_data(result, page, limit)

    return {
        "total": len(result),
        "page": page,
        "limit": limit,
        "patients": paginated_result,
    }


# =========================
# 3. Get Single Patient
# =========================
@app.get("/patients/{patient_id}")
def get_patient(patient_id: int):
    patient = find_patient_by_id(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


# =========================
# 4. Add Patient
# =========================
@app.post("/patients")
def add_patient(patient: Patient):
    if find_patient_by_id(patient.id):
        raise HTTPException(status_code=400, detail="Patient ID already exists")

    patients.append(patient.model_dump())
    return {"message": "Patient added successfully", "patient": patient}


# =========================
# 5. Update Patient
# =========================
@app.put("/patients/{patient_id}")
def update_patient(patient_id: int, updated_patient: Patient):
    for i, patient in enumerate(patients):
        if patient["id"] == patient_id:
            patients[i] = updated_patient.model_dump()
            return {"message": "Patient updated successfully", "patient": updated_patient}

    raise HTTPException(status_code=404, detail="Patient not found")


# =========================
# 6. Delete Patient
# =========================
@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: int):
    for i, patient in enumerate(patients):
        if patient["id"] == patient_id:
            deleted_patient = patients.pop(i)
            return {"message": "Patient deleted successfully", "patient": deleted_patient}

    raise HTTPException(status_code=404, detail="Patient not found")


# =========================
# 7. Get Patient Appointments
# =========================
@app.get("/patients/{patient_id}/appointments")
def get_patient_appointments(patient_id: int):
    patient = find_patient_by_id(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    patient_appointments = [
        appointment for appointment in appointments
        if appointment["patient_id"] == patient_id
    ]

    return {
        "patient": patient,
        "appointments": patient_appointments
    }


# =========================
# 8. Get All Doctors
# Search + Sorting + Pagination
# =========================
@app.get("/doctors")
def get_doctors(
    specialization: Optional[str] = None,
    sort_by: Optional[str] = Query(None, pattern="^(name|experience)$"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
):
    result = doctors.copy()

    if specialization:
        result = [
            d for d in result
            if specialization.lower() in d["specialization"].lower()
        ]

    if sort_by:
        reverse_order = order == "desc"
        result = sorted(result, key=lambda x: x[sort_by], reverse=reverse_order)

    paginated_result = paginate_data(result, page, limit)

    return {
        "total": len(result),
        "page": page,
        "limit": limit,
        "doctors": paginated_result,
    }


# =========================
# 9. Get Single Doctor
# =========================
@app.get("/doctors/{doctor_id}")
def get_doctor(doctor_id: int):
    doctor = find_doctor_by_id(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor


# =========================
# 10. Add Doctor
# =========================
@app.post("/doctors")
def add_doctor(doctor: Doctor):
    if find_doctor_by_id(doctor.id):
        raise HTTPException(status_code=400, detail="Doctor ID already exists")

    doctors.append(doctor.model_dump())
    return {"message": "Doctor added successfully", "doctor": doctor}


# =========================
# 11. Update Doctor
# =========================
@app.put("/doctors/{doctor_id}")
def update_doctor(doctor_id: int, updated_doctor: Doctor):
    for i, doctor in enumerate(doctors):
        if doctor["id"] == doctor_id:
            doctors[i] = updated_doctor.model_dump()
            return {"message": "Doctor updated successfully", "doctor": updated_doctor}

    raise HTTPException(status_code=404, detail="Doctor not found")


# =========================
# 12. Delete Doctor
# =========================
@app.delete("/doctors/{doctor_id}")
def delete_doctor(doctor_id: int):
    for i, doctor in enumerate(doctors):
        if doctor["id"] == doctor_id:
            deleted_doctor = doctors.pop(i)
            return {"message": "Doctor deleted successfully", "doctor": deleted_doctor}

    raise HTTPException(status_code=404, detail="Doctor not found")


# =========================
# 13. Get Doctor Appointments
# =========================
@app.get("/doctors/{doctor_id}/appointments")
def get_doctor_appointments(doctor_id: int):
    doctor = find_doctor_by_id(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    doctor_appointments = [
        appointment for appointment in appointments
        if appointment["doctor_id"] == doctor_id
    ]

    return {
        "doctor": doctor,
        "appointments": doctor_appointments
    }


# =========================
# 14. Get All Appointments
# Search + Sorting + Pagination
# =========================
@app.get("/appointments")
def get_appointments(
    status: Optional[str] = None,
    sort_by: Optional[str] = Query(None, pattern="^(date|time|status)$"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
):
    result = appointments.copy()

    if status:
        result = [a for a in result if status.lower() in a["status"].lower()]

    if sort_by:
        reverse_order = order == "desc"
        result = sorted(result, key=lambda x: x[sort_by], reverse=reverse_order)

    paginated_result = paginate_data(result, page, limit)

    return {
        "total": len(result),
        "page": page,
        "limit": limit,
        "appointments": paginated_result,
    }


# =========================
# 15. Get Single Appointment
# =========================
@app.get("/appointments/{appointment_id}")
def get_appointment(appointment_id: int):
    appointment = find_appointment_by_id(appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appointment


# =========================
# 16. Add Appointment
# Multi-step Workflow
# =========================
@app.post("/appointments")
def add_appointment(appointment: Appointment):
    if find_appointment_by_id(appointment.id):
        raise HTTPException(status_code=400, detail="Appointment ID already exists")

    patient = find_patient_by_id(appointment.patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    doctor = find_doctor_by_id(appointment.doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    if not doctor_is_available(appointment.doctor_id, appointment.date, appointment.time):
        raise HTTPException(status_code=400, detail="Doctor is not available at this date and time")

    appointment_data = appointment.model_dump()
    appointments.append(appointment_data)

    return {
        "message": "Appointment booked successfully",
        "appointment": appointment_data,
        "patient": patient,
        "doctor": doctor,
    }


# =========================
# 17. Update Appointment
# =========================
@app.put("/appointments/{appointment_id}")
def update_appointment(appointment_id: int, updated_appointment: Appointment):
    for i, appointment in enumerate(appointments):
        if appointment["id"] == appointment_id:
            patient = find_patient_by_id(updated_appointment.patient_id)
            if not patient:
                raise HTTPException(status_code=404, detail="Patient not found")

            doctor = find_doctor_by_id(updated_appointment.doctor_id)
            if not doctor:
                raise HTTPException(status_code=404, detail="Doctor not found")

            for other_appointment in appointments:
                if (
                    other_appointment["id"] != appointment_id
                    and other_appointment["doctor_id"] == updated_appointment.doctor_id
                    and other_appointment["date"] == updated_appointment.date
                    and other_appointment["time"] == updated_appointment.time
                    and other_appointment["status"].lower() == "booked"
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="Doctor is not available at this date and time"
                    )

            appointments[i] = updated_appointment.model_dump()
            return {
                "message": "Appointment updated successfully",
                "appointment": updated_appointment,
            }

    raise HTTPException(status_code=404, detail="Appointment not found")


# =========================
# 18. Delete Appointment
# =========================
@app.delete("/appointments/{appointment_id}")
def delete_appointment(appointment_id: int):
    for i, appointment in enumerate(appointments):
        if appointment["id"] == appointment_id:
            deleted_appointment = appointments.pop(i)
            return {
                "message": "Appointment deleted successfully",
                "appointment": deleted_appointment,
            }

    raise HTTPException(status_code=404, detail="Appointment not found")


# =========================
# 19. Complete Appointment
# Multi-step Workflow
# =========================
@app.post("/appointments/{appointment_id}/complete")
def complete_appointment(appointment_id: int):
    appointment = find_appointment_by_id(appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if appointment["status"].lower() != "booked":
        raise HTTPException(status_code=400, detail="Only booked appointments can be completed")

    appointment["status"] = "Completed"

    patient = find_patient_by_id(appointment["patient_id"])
    doctor = find_doctor_by_id(appointment["doctor_id"])

    return {
        "message": "Appointment completed successfully",
        "appointment": appointment,
        "patient": patient,
        "doctor": doctor,
    }


# =========================
# 20. Cancel Appointment
# Multi-step Workflow
# =========================
@app.post("/appointments/{appointment_id}/cancel")
def cancel_appointment(appointment_id: int):
    appointment = find_appointment_by_id(appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if appointment["status"].lower() == "completed":
        raise HTTPException(status_code=400, detail="Completed appointment cannot be cancelled")

    appointment["status"] = "Cancelled"

    patient = find_patient_by_id(appointment["patient_id"])
    doctor = find_doctor_by_id(appointment["doctor_id"])

    return {
        "message": "Appointment cancelled successfully",
        "appointment": appointment,
        "patient": patient,
        "doctor": doctor,
    }
