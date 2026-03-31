from pydantic import BaseModel


class StandardCount(BaseModel):
    standard: int
    count: int


class YearlyCount(BaseModel):
    year: int
    count: int


class DashboardStats(BaseModel):
    total_students: int
    total_teachers: int
    standard_wise_counts: list[StandardCount]
    yearly_student_counts: list[YearlyCount]
