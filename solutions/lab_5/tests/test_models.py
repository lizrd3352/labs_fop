import pytest
from course_tracker.models import Student, Lab, Submission
from datetime import date


def test_student_creation():
    student = Student("s001", "Иван Иванов", "ПИ-101")
    assert student.student_id == "s001"
    assert student.full_name == "Иван Иванов"


def test_student_empty_id():
    with pytest.raises(ValueError):
        Student("", "Иван Иванов", "ПИ-101")


def test_student_empty_name():
    with pytest.raises(ValueError):
        Student("s001", "   ", "ПИ-101")


def test_lab_creation():
    lab = Lab(
        "lab01",
        "Python",
        "Основы Python",
        100,
        date(2026, 12, 20),
        ["python"]
    )
    assert lab.lab_id == "lab01"
    assert lab.max_score == 100


def test_submission_negative_score():
    with pytest.raises(ValueError):
        Submission("s001", "lab01", 1, -5)
