from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.redis import invalidate_cache
from app.core.security import create_access_token, hash_password, verify_password
from app.models.student import Student, StudentDocument
from app.schemas.common import TokenResponse
from app.schemas.student import (
    StudentDocumentOut,
    StudentListOut,
    StudentLogin,
    StudentOut,
    StudentSignup,
    StudentUpdate,
)

router = APIRouter(prefix="/students", tags=["Students"])


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def student_signup(data: StudentSignup, db: Session = Depends(get_db)):
    existing = db.query(Student).filter(Student.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    student = Student(
        first_name=data.first_name,
        middle_name=data.middle_name,
        surname=data.surname,
        address_line1=data.address_line1,
        address_line2=data.address_line2,
        dob=data.dob,
        standard=data.standard,
        parent_mobile=data.parent_mobile,
        email=data.email,
        password_hash=hash_password(data.password),
        profile_photo_url=data.profile_photo_url,
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    invalidate_cache("dashboard:*")

    token = create_access_token({"sub": str(student.id), "user_type": "student"})
    return TokenResponse(access_token=token, user_type="student", user_id=str(student.id))


@router.post("/login", response_model=TokenResponse)
def student_login(data: StudentLogin, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.email == data.email).first()
    if not student or not verify_password(data.password, student.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": str(student.id), "user_type": "student"})
    return TokenResponse(access_token=token, user_type="student", user_id=str(student.id))


@router.get("/{student_id}", response_model=StudentOut)
def get_student(student_id: UUID, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.put("/{student_id}", response_model=StudentOut)
def update_student(student_id: UUID, data: StudentUpdate, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)
    invalidate_cache("dashboard:*")
    return student


@router.get("/", response_model=list[StudentListOut])
def list_students(standard: int | None = None, db: Session = Depends(get_db)):
    query = db.query(Student)
    if standard is not None:
        query = query.filter(Student.standard == standard)
    return query.order_by(Student.first_name).all()


# Document endpoints
@router.post("/{student_id}/documents", response_model=StudentDocumentOut, status_code=201)
def add_student_document(student_id: UUID, file_name: str, s3_key: str, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    doc = StudentDocument(student_id=student_id, file_name=file_name, s3_key=s3_key)
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.delete("/{student_id}/documents/{doc_id}", status_code=204)
def delete_student_document(student_id: UUID, doc_id: UUID, db: Session = Depends(get_db)):
    doc = (
        db.query(StudentDocument).filter(StudentDocument.id == doc_id, StudentDocument.student_id == student_id).first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc)
    db.commit()
