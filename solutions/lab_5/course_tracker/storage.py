import json
from datetime import date, datetime
from .models import Student, Lab, Submission
from .services import Course
import csv
import os
import tempfile

def save_course(course, filename):
    data = {
        "students": [],
        "labs": [],
        "submissions": []
    }
    for student in course.students.values():
        data["students"].append({
            "student_id": student.student_id,
            "full_name": student.full_name,
            "group": student.group,
            "registration_date": student.registration_date.isoformat(),
            "is_active": student.is_active
        })
    for lab in course.labs.values():
        data["labs"].append({
            "lab_id": lab.lab_id,
            "title": lab.title,
            "description": lab.description,
            "max_score": lab.max_score,
            "deadline": lab.deadline.isoformat(),
            "tags": list(lab.tags)
        })
    for submission in course.submissions:
        data["submissions"].append({
            "student_id": submission.student_id,
            "lab_id": submission.lab_id,
            "attempt": submission.attempt,
            "score": submission.score,
            "submitted_at": submission.submitted_at.isoformat(),
            "comment": submission.comment,
            "status": submission.status
        })
    directory = os.path.dirname(os.path.abspath(filename))
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=directory,
            delete=False
        ) as file:
            temp_name = file.name
            json.dump(data, file, ensure_ascii=False, indent=4)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_name, filename)
    except Exception:
        if temp_name is not None and os.path.exists(temp_name):
            os.remove(temp_name)
        raise


def load_course(filename):
    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)
    course = Course()
    for student_data in data["students"]:
        student = Student(
            student_data["student_id"],
            student_data["full_name"],
            student_data["group"]
        )
        student.registration_date = date.fromisoformat(
            student_data["registration_date"]
        )
        student.is_active = student_data["is_active"]
        course.add_student(student)
    for lab_data in data["labs"]:
        lab = Lab(
            lab_data["lab_id"],
            lab_data["title"],
            lab_data["description"],
            lab_data["max_score"],
            date.fromisoformat(lab_data["deadline"]),
            lab_data["tags"]
        )
        course.add_lab(lab)
    for submission_data in data["submissions"]:
        submission = Submission(
            submission_data["student_id"],
            submission_data["lab_id"],
            submission_data["attempt"],
            submission_data["score"],
            submission_data["comment"]
        )

        submission.submitted_at = datetime.fromisoformat(
            submission_data["submitted_at"]
        )
        submission.status = submission_data["status"]
        course.submissions.append(submission)
    return course
def export_csv(course, filename):
    directory = os.path.dirname(filename)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["type", "id", "name", "group", "lab_id",
                         "score", "status", "attempt"])
        for student in course.iter_students():
            writer.writerow([
                "student",
                student.student_id,
                student.full_name,
                student.group,
                "", "", "", ""
            ])
        for submission in course.iter_submissions():
            writer.writerow([
                "submission",
                submission.student_id,
                "",
                "",
                submission.lab_id,
                submission.score,
                submission.status,
                submission.attempt
            ])
def import_students_csv(course, filename):
    imported = 0
    errors = []
    with open(filename, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row_number, row in enumerate(reader, start=2):
            try:
                student = Student(
                    row["student_id"],
                    row["full_name"],
                    row["group"]
                )
                course.add_student(student)
                imported += 1
            except Exception as error:
                errors.append(f"Строка {row_number}: {error}")
    return imported, errors
def import_labs_csv(course, filename):
    imported = 0
    errors = []
    with open(filename, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row_number, row in enumerate(reader, start=2):
            try:
                lab = Lab(
                    row["lab_id"],
                    row["title"],
                    row["description"],
                    int(row["max_score"]),
                    date.fromisoformat(row["deadline"]),
                    row["tags"].split(";")
                )
                course.add_lab(lab)
                imported += 1
            except Exception as error:
                errors.append(f"Строка {row_number}: {error}")
    return imported

def import_submissions_csv(course, filename):
    imported = 0
    errors = []
    with open(filename, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row_number, row in enumerate(reader, start=2):
            try:
                submission = course.submit(
                    row["student_id"],
                    row["lab_id"],
                    int(row["score"]),
                    row.get("comment", "")
                )
                if row["status"] == "accepted":
                    submission.accept()
                elif row["status"] == "rejected":
                    submission.reject()
                imported += 1
            except Exception as error:
                errors.append(f"Строка {row_number}: {error}")
    return imported, errors

def import_csv(course, filename):
    imported = 0
    errors = []
    with open(filename, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row_number, row in enumerate(reader, start=2):
            try:
                if row["type"] == "student":
                    student = Student(
                        row["id"],
                        row["name"],
                        row["group"]
                    )
                    course.add_student(student)
                elif row["type"] == "lab":
                    lab = Lab(
                        row["id"],
                        row["name"],
                        row["description"],
                        int(row["max_score"]),
                        date.fromisoformat(row["deadline"]),
                        row["tags"].split(";")
                    )
                    course.add_lab(lab)
                elif row["type"] == "submission":
                    submission = course.submit(
                        row["id"],
                        row["lab_id"],
                        float(row["score"]),
                        attempt=int(row["attempt"])
                    )
                    if row["status"] == "accepted":
                        submission.accept()
                    elif row["status"] == "rejected":
                        submission.reject()
                else:
                    raise ValueError("Неизвестный тип записи")
                imported += 1
            except Exception as error:
                errors.append(f"Строка {row_number}: {error}")
    return imported, errors
