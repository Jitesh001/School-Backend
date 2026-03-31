from fastapi import APIRouter, Depends
from sqlalchemy import extract, func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.redis import get_cached, set_cached
from app.models.student import Student
from app.models.teacher import Teacher
from app.schemas.dashboard import DashboardStats, StandardCount, YearlyCount

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    cached = get_cached("dashboard:stats")
    if cached:
        return DashboardStats(**cached)

    total_students = db.query(func.count(Student.id)).scalar() or 0
    total_teachers = db.query(func.count(Teacher.id)).scalar() or 0

    standard_rows = (
        db.query(Student.standard, func.count(Student.id)).group_by(Student.standard).order_by(Student.standard).all()
    )
    standard_wise_counts = [StandardCount(standard=row[0], count=row[1]) for row in standard_rows]

    year_rows = (
        db.query(extract("year", Student.created_at).label("year"), func.count(Student.id))
        .group_by("year")
        .order_by("year")
        .all()
    )
    yearly_student_counts = [YearlyCount(year=int(row[0]), count=row[1]) for row in year_rows]

    stats = DashboardStats(
        total_students=total_students,
        total_teachers=total_teachers,
        standard_wise_counts=standard_wise_counts,
        yearly_student_counts=yearly_student_counts,
    )

    set_cached("dashboard:stats", stats.model_dump(), ttl=300)
    return stats
