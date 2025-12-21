import requests
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import AddStudent

router = APIRouter()  # NO PREFIX HERE

AGENT_URL = "https://imani-littlish-mckenna.ngrok-free.dev/chatbox"

# =========================
# CREATE STUDENT
# =========================
@router.post("/")
def create_student(data: dict, db: Session = Depends(get_db)):
    new_student = AddStudent(**data)
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student


# =========================
# LIST STUDENTS
# =========================
@router.get("/")
def list_students(db: Session = Depends(get_db)):
    return db.query(AddStudent).all()


# =========================
# GET STUDENT BY ID
# =========================
@router.get("/{student_id}")
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(AddStudent).filter(AddStudent.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


# =========================
# UPDATE STUDENT (FIXED ✅)
# =========================
@router.put("/{student_id}")
def update_student(student_id: int, data: dict, db: Session = Depends(get_db)):
    student = db.query(AddStudent).filter(AddStudent.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # ---- 1️⃣ UPDATE DATABASE (SOURCE OF TRUTH) ----
    for key, value in data.items():
        setattr(student, key, value)

    db.commit()
    db.refresh(student)

    # ---- 2️⃣ AGENT PROMPT (ALL FIELDS INCLUDED) ----
    agent_prompt = f"""
You are an assistant that MUST call tools.

RULES:
- Do NOT ask follow-up questions
- Do NOT explain anything
- ALWAYS call the update_student tool

TASK:
Update an existing student record.

STUDENT IDENTIFIER:
Email: {student.email}

UPDATED DATA:
"""

    # Dynamically include ALL updated fields
    for key, value in data.items():
        agent_prompt += f"- {key}: {value}\n"

    # ---- 3️⃣ CALL AGENT (BEST EFFORT) ----
    try:
        response = requests.post(
            AGENT_URL,
            json={
                "message": agent_prompt,
                "thread_id": f"update-student-{student.id}"
            },
            timeout=10
        )
        response.raise_for_status()
    except Exception as e:
        # Agent failure must NOT break API
        print("⚠️ Agent call failed:", str(e))

    return student


# =========================
# DELETE STUDENT
# =========================
@router.delete("/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(AddStudent).filter(AddStudent.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()
    return {"message": "Student deleted successfully"}
