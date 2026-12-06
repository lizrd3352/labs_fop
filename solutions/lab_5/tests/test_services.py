import pytest
from course_tracker.services import Course
from course_tracker.models import Student, Lab
from datetime import date


def create_course():
    course = Course()
    course.add_student(Student("s001", "Иван Иванов", "ПИ-101"))
    course.add_lab(
        Lab("lab01", "Python", "Основы Python", 100,
            date(2026, 12, 20), ["python"])
    )
    return course


def test_duplicate_student():
    course = create_course()
    with pytest.raises(ValueError):
        course.add_student(Student("s001", "Пётр Петров", "ПИ-102"))


def test_submit_valid_score():
    course = create_course()
    submission = course.submit("s001", "lab01", 80)
    assert submission.score == 80


def test_submit_score_above_max():
    course = create_course()
    with pytest.raises(ValueError):
        course.submit("s001", "lab01", 150)


def test_multiple_attempts_and_best_score():
    course = create_course()
    course.submit("s001", "lab01", 50)
    course.submit("s001", "lab01", 90)

    submissions = course.get_student_submissions("s001")
    assert len(submissions) == 2
    assert max(s.score for s in submissions) == 90


def test_student_average_score():
    course = create_course()
    course.submit("s001", "lab01", 80)
    assert course.get_student_average_score("s001") == 80


def test_missing_labs():
    course = create_course()
    missing = course.get_missing_submissions("lab01")
    assert len(missing) == 1
    assert missing[0].student_id == "s001"
