import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from database import get_db, StudentDB, UserDB, TeacherDB
from sqlalchemy.orm import Session
from pwdlib import PasswordHash
import jwt
from datetime import datetime, timedelta, timezone
from fastapi.security import HTTPBearer
from fastapi.responses import JSONResponse
from fastapi.requests import Request

app = FastAPI()
pwd = PasswordHash.recommended()
security = HTTPBearer()

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_methods=["*"],
    allow_headers=["*"]
)

def verify_token(
        credentials = Depends(security),
        db: Session = Depends(get_db)
        ):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload["sub"])

        user = db.get(UserDB, user_id)

        if user is None:
            raise HTTPException(
                status_code=401,
                detail="User not found"
                )
        
        return user
    
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

def require_admin(current_user = Depends(verify_token)):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return current_user

class StudentNotFound(Exception):
    pass

class Student(BaseModel):
    name: str
    score: int = Field(ge=0, le=100)
    teacher_id: int

class TeacherResponse(BaseModel):
    id: int
    name: str

    model_config = {
        "from_attributes": True
    }

class StudentResponse(BaseModel):
    id: int
    name: str
    score: int
    teacher: TeacherResponse

    model_config = {
        "from_attributes": True
    }

class UserCreate(BaseModel):
    email: str
    password: str

class UpdateStudent(BaseModel):
    name: str | None = None
    score: int | None = Field(default=None, ge=0, le=100)
    teacher_id: int | None = None

class UserResponse(BaseModel):
    id: int
    email: str

class UserLogin(BaseModel):
    email: str
    password: str

@app.exception_handler(StudentNotFound)
async def student_noy_found_hnadler(request: Request, exc: StudentNotFound):
    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "error": "Student not found"
        }
    )

@app.get("/students", response_model=list[StudentResponse])
def get_students(
    db: Session = Depends(get_db),
    current_user = Depends(verify_token)
    ):
    return db.query(StudentDB).all()

@app.get("/students/search")
def search_students(
    score: int, 
    db: Session = Depends(get_db),
    current_user = Depends(verify_token)
    ):
    students = db.query(StudentDB).filter(StudentDB.score == score).all()

    return students

@app.get("/students/{student_id}")
def get_student(
    student_id: int, 
    db: Session = Depends(get_db),
    current_user = Depends(verify_token)
    ):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if student is None:
        raise StudentNotFound()
    return student

@app.post("/students", status_code=201)
def create_student(
    student: Student, 
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
    ):
    teacher = db.query(TeacherDB).filter(TeacherDB.id == student.teacher_id).first()

    if teacher is None:
        raise HTTPException(
            status_code=404,
            detail="Teacher not found"
        )

    new_student = StudentDB(
        name=student.name,
        score=student.score,
        teacher_id=student.teacher_id
    )
    
    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return new_student

@app.patch("/students/{student_id}")
def update_student(
    student_id: int, 
    update: UpdateStudent, 
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
    ):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    if update.teacher_id is not None:
        teacher = db.query(TeacherDB).filter(
        TeacherDB.id == update.teacher_id
        ).first()

        if teacher is None:
            raise HTTPException(
            status_code=404,
            detail="Teacher not found"
            )
    
    updates = update.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)

    return student

@app.delete("/students/{student_id}")
def delete_student(
    student_id: int, 
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if student is None:
        raise HTTPException(
        status_code=404,
        detail="Student not found"
        )

    db.delete(student)
    db.commit()

    return student

@app.delete("/teachers/{teacher_id}")
def delete_teacher(
    teacher_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    teacher = db.query(TeacherDB).filter(TeacherDB.id == teacher_id).first()

    if teacher is None:
        raise HTTPException(
            status_code=404,
            detail="Teacher not found"
        )

    if teacher.students:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete teacher with assigned students"
        )

    db.delete(teacher)
    db.commit()

    return teacher

@app.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(UserDB).filter(UserDB.email == user.email).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    password_hash = pwd.hash(user.password)

    new_user = UserDB(
        email=user.email,
        password_hash=password_hash
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    existing_user = db.query(UserDB).filter(UserDB.email == user.email).first()

    if existing_user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # pwd.verify(user.password, existing_user.password_hash)

    if not pwd.verify(user.password, existing_user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token_data = {
        "sub": str(existing_user.id),
        "role": existing_user.role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
    }

    access_token = jwt.encode(
        token_data,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

