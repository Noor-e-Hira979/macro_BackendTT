# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.session import engine
from app.db import models

# === Import all routers ===
from app.api.v1 import auth, students, progress, recommend, chatbot, add_student

# === Create all tables ===
# This line automatically creates any new models (like AddStudent) in your PostgreSQL DB
models.Base.metadata.create_all(bind=engine)

# === Initialize the FastAPI app ===
app = FastAPI(title="Lab Progression API")

# === CORS middleware ===
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # You can restrict this to your frontend URL later (e.g. "http://localhost:3000")
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === Include Routers ===
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(students.router, prefix="/api/v1/students", tags=["Students"])
app.include_router(progress.router, prefix="/api/v1/progress", tags=["Progress"])
app.include_router(recommend.router, prefix="/api/v1/recommend", tags=["Recommend"])
app.include_router(chatbot.router, prefix="/api/v1/chatbot", tags=["Chatbot"])

# ⭐ NEW ADD STUDENT ROUTER ⭐
app.include_router(add_student.router, prefix="/api/v1/add_student", tags=["Add Student"])

# === Root endpoint ===
@app.get("/")
def root():
    return {"message": "Backend running successfully 🚀"}
