from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.redis import invalidate_cache
from app.core.security import create_access_token, hash_password, verify_password
from app.models.teacher import Teacher, TeacherDocument, TeachingSubject
from app.schemas.common import TokenResponse
from app.schemas.teacher import (
    SubjectCreate,
    SubjectOut,
    TeacherDocumentOut,
    TeacherListOut,
    TeacherLogin,
    TeacherOut,
    TeacherSignup,
    TeacherUpdate,
)

router = APIRouter(prefix="/teachers", tags=["Teachers"])


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def teacher_signup(data: TeacherSignup, db: Session = Depends(get_db)):
    existing = db.query(Teacher).filter(Teacher.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    teacher = Teacher(
        first_name=data.first_name,
        middle_name=data.middle_name,
        surname=data.surname,
        address_line1=data.address_line1,
        address_line2=data.address_line2,
        dob=data.dob,
        qualification=data.qualification,
        mobile=data.mobile,
        email=data.email,
        password_hash=hash_password(data.password),
        profile_photo_url=data.profile_photo_url,
    )
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    invalidate_cache("dashboard:*")

    token = create_access_token({"sub": str(teacher.id), "user_type": "teacher"})
    return TokenResponse(access_token=token, user_type="teacher", user_id=str(teacher.id))


@router.post("/login", response_model=TokenResponse)
def teacher_login(data: TeacherLogin, db: Session = Depends(get_db)):
    teacher = db.query(Teacher).filter(Teacher.email == data.email).first()
    if not teacher or not verify_password(data.password, teacher.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": str(teacher.id), "user_type": "teacher"})
    return TokenResponse(access_token=token, user_type="teacher", user_id=str(teacher.id))


@router.get("/{teacher_id}", response_model=TeacherOut)
def get_teacher(teacher_id: UUID, db: Session = Depends(get_db)):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return teacher


@router.put("/{teacher_id}", response_model=TeacherOut)
def update_teacher(teacher_id: UUID, data: TeacherUpdate, db: Session = Depends(get_db)):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(teacher, field, value)

    db.commit()
    db.refresh(teacher)
    return teacher


@router.get("/", response_model=list[TeacherListOut])
def list_teachers(db: Session = Depends(get_db)):
    return db.query(Teacher).order_by(Teacher.first_name).all()


# Subject endpoints
@router.post("/{teacher_id}/subjects", response_model=SubjectOut, status_code=201)
def add_subject(teacher_id: UUID, data: SubjectCreate, db: Session = Depends(get_db)):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")

    subject = TeachingSubject(teacher_id=teacher_id, subject_name=data.subject_name)
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject


@router.delete("/{teacher_id}/subjects/{subject_id}", status_code=204)
def delete_subject(teacher_id: UUID, subject_id: UUID, db: Session = Depends(get_db)):
    subject = (
        db.query(TeachingSubject)
        .filter(TeachingSubject.id == subject_id, TeachingSubject.teacher_id == teacher_id)
        .first()
    )
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    db.delete(subject)
    db.commit()


# Document endpoints
@router.post("/{teacher_id}/documents", response_model=TeacherDocumentOut, status_code=201)
def add_teacher_document(teacher_id: UUID, file_name: str, s3_key: str, db: Session = Depends(get_db)):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")

    doc = TeacherDocument(teacher_id=teacher_id, file_name=file_name, s3_key=s3_key)
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.delete("/{teacher_id}/documents/{doc_id}", status_code=204)
def delete_teacher_document(teacher_id: UUID, doc_id: UUID, db: Session = Depends(get_db)):
    doc = (
        db.query(TeacherDocument).filter(TeacherDocument.id == doc_id, TeacherDocument.teacher_id == teacher_id).first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc)
    db.commit()
