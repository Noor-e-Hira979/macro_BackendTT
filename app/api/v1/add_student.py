import requests
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models import AddStudent

router = APIRouter()  # NO PREFIX HERE

AGENT_URL = "https://imani-littlish-mckenna.ngrok-free.dev/chatbox"


@router.post("/")
def create_student(data: dict, db: Session = Depends(get_db)):
    new_student = AddStudent(**data)
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student


@router.get("/")
def list_students(db: Session = Depends(get_db)):
    return db.query(AddStudent).all()


@router.get("/{student_id}")
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(AddStudent).filter(AddStudent.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.put("/{student_id}")
def update_student(student_id: int, data: dict, db: Session = Depends(get_db)):
    student = db.query(AddStudent).filter(AddStudent.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # Update DB fields
    for key, value in data.items():
        setattr(student, key, value)

    db.commit()
    db.refresh(student)


    agent_prompt = f"""
Update the student with email {student.email} in the system.
The new attributes are:
"""
    for key, value in data.items():
        agent_prompt += f"- {key}: {value}\n"

   
    try:
        response = requests.post(
            AGENT_URL,
            json={"message": agent_prompt},
            timeout=10
        )
        response.raise_for_status()
    except Exception as e:
        # Agent failure should NOT break API
        print("Agent call failed:", str(e))

    return student


@router.delete("/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(AddStudent).filter(AddStudent.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()
    return {"message": "Student deleted successfully"}