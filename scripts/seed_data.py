"""Seed script to populate the database with realistic dummy data."""

import random
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.student import Student, StudentDocument
from app.models.teacher import Teacher, TeacherDocument, TeachingSubject

FIRST_NAMES_MALE = [
    "Aarav",
    "Vivaan",
    "Aditya",
    "Vihaan",
    "Arjun",
    "Sai",
    "Reyansh",
    "Ayaan",
    "Krishna",
    "Ishaan",
    "Shaurya",
    "Atharva",
    "Advait",
    "Dhruv",
    "Kabir",
    "Ritvik",
    "Aarush",
    "Kian",
    "Darsh",
    "Veer",
    "Rudra",
    "Arnav",
    "Samar",
    "Yash",
    "Dev",
    "Rohan",
    "Kunal",
    "Nikhil",
    "Pranav",
    "Harsh",
]
FIRST_NAMES_FEMALE = [
    "Ananya",
    "Diya",
    "Myra",
    "Sara",
    "Aanya",
    "Aadhya",
    "Isha",
    "Riya",
    "Prisha",
    "Anika",
    "Kavya",
    "Navya",
    "Tara",
    "Sia",
    "Pooja",
    "Meera",
    "Nisha",
    "Sneha",
    "Ankita",
    "Shruti",
    "Tanvi",
    "Aditi",
    "Kiara",
    "Mahi",
    "Saanvi",
    "Avni",
    "Kriti",
    "Rhea",
    "Zara",
    "Pihu",
]
MIDDLE_NAMES = [
    "Ramesh",
    "Suresh",
    "Mahesh",
    "Rajesh",
    "Dinesh",
    "Ganesh",
    "Pramod",
    "Vijay",
    "Sanjay",
    "Ajay",
    "Manoj",
    "Prakash",
    "Sunil",
    "Anil",
    "Nilesh",
    "Ashok",
    "Deepak",
    "Ravi",
    "Amit",
    "Sachin",
]
SURNAMES = [
    "Patil",
    "Deshmukh",
    "Kulkarni",
    "Joshi",
    "Sharma",
    "Deshpande",
    "Bhosale",
    "Jadhav",
    "More",
    "Pawar",
    "Shinde",
    "Chavan",
    "Kale",
    "Gaikwad",
    "Nikam",
    "Sawant",
    "Mane",
    "Rane",
    "Thakur",
    "Gupta",
    "Verma",
    "Yadav",
    "Reddy",
    "Nair",
    "Iyer",
    "Pillai",
    "Mehta",
    "Patel",
    "Shah",
    "Malhotra",
]
QUALIFICATIONS = [
    "M.Ed",
    "B.Ed",
    "M.A. Education",
    "M.Sc. Mathematics",
    "M.Sc. Physics",
    "M.A. English",
    "M.A. Hindi",
    "M.A. Marathi",
    "M.Sc. Chemistry",
    "M.Sc. Biology",
    "M.A. History",
    "M.A. Geography",
    "B.P.Ed",
    "M.Com",
    "M.A. Sanskrit",
    "Ph.D. Education",
    "M.Sc. Computer Science",
]
SUBJECTS = [
    "Mathematics",
    "English",
    "Hindi",
    "Marathi",
    "Science",
    "Social Studies",
    "Physics",
    "Chemistry",
    "Biology",
    "History",
    "Geography",
    "Computer Science",
    "Physical Education",
    "Art & Craft",
    "Sanskrit",
    "Environmental Science",
    "Moral Science",
    "Music",
]
ADDRESSES_LINE1 = [
    "42, Ganesh Nagar",
    "15, Shivaji Road",
    "78, MG Road",
    "23, Station Road",
    "91, Laxmi Colony",
    "56, Nehru Nagar",
    "34, Tilak Path",
    "67, Patel Street",
    "12, Ambedkar Road",
    "88, Savarkar Marg",
    "45, Gandhi Chowk",
    "33, Subhash Nagar",
    "19, Rajiv Gandhi Road",
    "72, Indira Nagar",
    "51, Vivekananda Colony",
]
ADDRESSES_LINE2 = [
    "Near Bus Stand, Nashik",
    "Opposite City Hospital, Pune",
    "Behind Shiv Temple, Nagpur",
    "Near Railway Station, Aurangabad",
    "Main Bazaar, Kolhapur",
    "Shivaji Nagar, Solapur",
    "Camp Area, Satara",
    "Near Post Office, Sangli",
    "Market Yard, Ahmednagar",
    "Civil Lines, Amravati",
    "Near School, Jalgaon",
    "Old City, Dhule",
    "Near Masjid, Latur",
    "Temple Road, Nanded",
    "College Road, Ratnagiri",
]
DOC_NAMES_STUDENT = [
    "Birth Certificate",
    "Aadhar Card",
    "Previous School TC",
    "Report Card",
    "Caste Certificate",
    "Medical Certificate",
]
DOC_NAMES_TEACHER = [
    "B.Ed Certificate",
    "Degree Certificate",
    "Aadhar Card",
    "PAN Card",
    "Experience Letter",
    "Appointment Letter",
]
YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]


def random_dob_student(standard: int) -> date:
    age = standard + 5 + random.randint(0, 1)
    base = date(2026 - age, 1, 1)
    return base + timedelta(days=random.randint(0, 364))


def random_dob_teacher() -> date:
    age = random.randint(28, 55)
    base = date(2026 - age, 1, 1)
    return base + timedelta(days=random.randint(0, 364))


def random_phone() -> str:
    return f"9{random.randint(100000000, 999999999)}"


def seed():
    db = SessionLocal()
    hashed_pw = hash_password("password123")

    # Create students — ~25-40 per standard, across multiple years
    student_count = 0
    for standard in range(1, 11):
        num_students = random.randint(25, 40)
        for _i in range(num_students):
            is_female = random.random() < 0.48
            fname = random.choice(FIRST_NAMES_FEMALE if is_female else FIRST_NAMES_MALE)
            mname = random.choice(MIDDLE_NAMES)
            sname = random.choice(SURNAMES)
            email = f"{fname.lower()}.{sname.lower()}.std{standard}.{random.randint(100, 999)}@nvm.edu"

            created_year = random.choice(YEARS)
            created_at_date = date(created_year, random.randint(6, 7), random.randint(1, 28))

            student = Student(
                first_name=fname,
                middle_name=mname,
                surname=sname,
                address_line1=random.choice(ADDRESSES_LINE1),
                address_line2=random.choice(ADDRESSES_LINE2),
                dob=random_dob_student(standard),
                standard=standard,
                parent_mobile=random_phone(),
                email=email,
                password_hash=hashed_pw,
                profile_photo_url=None,
            )
            db.add(student)
            db.flush()

            # Override created_at for yearly distribution
            db.execute(Student.__table__.update().where(Student.id == student.id).values(created_at=created_at_date))

            # Add 1-3 documents for some students
            if random.random() < 0.6:
                for doc_name in random.sample(DOC_NAMES_STUDENT, k=random.randint(1, 3)):
                    doc = StudentDocument(
                        student_id=student.id,
                        file_name=doc_name,
                        s3_key=f"documents/students/{student.id}/{doc_name.lower().replace(' ', '_')}.pdf",
                    )
                    db.add(doc)

            student_count += 1

    # Create teachers — 30 teachers
    teacher_count = 0
    for _i in range(30):
        is_female = random.random() < 0.5
        fname = random.choice(FIRST_NAMES_FEMALE if is_female else FIRST_NAMES_MALE)
        mname = random.choice(MIDDLE_NAMES)
        sname = random.choice(SURNAMES)
        email = f"{fname.lower()}.{sname.lower()}.teacher.{random.randint(100, 999)}@nvm.edu"

        teacher = Teacher(
            first_name=fname,
            middle_name=mname,
            surname=sname,
            address_line1=random.choice(ADDRESSES_LINE1),
            address_line2=random.choice(ADDRESSES_LINE2),
            dob=random_dob_teacher(),
            qualification=random.choice(QUALIFICATIONS),
            mobile=random_phone(),
            email=email,
            password_hash=hashed_pw,
            profile_photo_url=None,
        )
        db.add(teacher)
        db.flush()

        # Add 2-4 subjects
        for subject in random.sample(SUBJECTS, k=random.randint(2, 4)):
            ts = TeachingSubject(teacher_id=teacher.id, subject_name=subject)
            db.add(ts)

        # Add 1-3 documents
        if random.random() < 0.7:
            for doc_name in random.sample(DOC_NAMES_TEACHER, k=random.randint(1, 3)):
                doc = TeacherDocument(
                    teacher_id=teacher.id,
                    file_name=doc_name,
                    s3_key=f"documents/teachers/{teacher.id}/{doc_name.lower().replace(' ', '_')}.pdf",
                )
                db.add(doc)

        teacher_count += 1

    db.commit()
    db.close()
    print(f"Seeded {student_count} students and {teacher_count} teachers.")


if __name__ == "__main__":
    seed()
