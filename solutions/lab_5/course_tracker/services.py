from .models import Submission
from copy import deepcopy
import time
from functools import wraps
import sys

def measure_time(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"Функция {func.__name__} выполнена за {elapsed:.6f} сек.")
        return result
    return wrapper

class CourseContext:
    def __init__(self, course):
        self.course = course
        self.snapshot = course.create_snapshot()
    def __enter__(self):
        print("Начало работы с курсом.")
        return self.course

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type:
            self.course.restore_snapshot(self.snapshot)
            print("Ошибка при работе с курсом:", exc_value)
            print("Изменения отменены.")
        else:
            print("Работа с курсом завершена.")
        return False

class Course:
    def __init__(self):
        self.students = {}
        self.labs = {}
        self.submissions = []
    def add_student(self, student):
        if student.student_id in self.students:
            raise ValueError("Студент с таким ID уже существует")
        self.students[student.student_id] = student
    def add_lab(self, lab):
        if lab.lab_id in self.labs:
            raise ValueError("Лабораторная с таким ID уже существует")
        self.labs[lab.lab_id] = lab
    def check_submission(self, student_id, lab_id, score):
        if student_id not in self.students:
            raise ValueError("Студент не найден")
        if lab_id not in self.labs:
            raise ValueError("Лабораторная не найдена")
        if self.students[student_id].is_active is False:
            raise ValueError("Студент неактивен")
        if score < 0:
            raise ValueError("Некорректное количество баллов")
        if score > self.labs[lab_id].max_score:
            raise ValueError("Некорректное количество баллов")
    def get_next_attempt(self, student_id, lab_id):
        attempt = 1
        for l in self.submissions:
            if l.student_id == student_id and l.lab_id == lab_id:
                attempt += 1
        return attempt

    def submit(self, student_id, lab_id, score, comment="", attempt=None):
        self.check_submission(student_id, lab_id, score)
        if attempt is None:
            attempt = self.get_next_attempt(student_id, lab_id)
        submission = Submission(student_id, lab_id, attempt, score, comment)
        self.submissions.append(submission)
        return submission
    def get_student(self, student_id):
        if student_id not in self.students:
            raise ValueError("Студент не найден")
        return self.students[student_id]
    def get_lab(self, lab_id):
        if lab_id not in self.labs:
            raise ValueError("Лабораторная не найдена")
        return self.labs[lab_id]
    def find_students(self, query):
        result = []
        for stu in self.students.values():
            if query.lower() in stu.full_name.lower():
                result.append(stu)
        return result
    def find_labs(self, query):
        result = []
        for llab in self.labs.values():
            if query.lower() in llab.title.lower():
                result.append(llab)
        return result
    def get_submission(self, student_id, lab_id, attempt):
        for submission in self.submissions:
            if (submission.student_id == student_id and submission.lab_id == lab_id and submission.attempt == attempt):
                return submission
        raise ValueError("Попытка сдачи не найдена")
    def accept_submission(self, student_id, lab_id, attempt):
        submission = self.get_submission(student_id, lab_id, attempt)
        submission.accept()
        return submission
    def reject_submission(self, student_id, lab_id, attempt):
        submission = self.get_submission(student_id, lab_id, attempt)
        submission.reject()
        return submission
    def get_submission_history(self, student_id, lab_id):
        history = []
        for submission in self.submissions:
            if (submission.student_id == student_id and submission.lab_id == lab_id):
                history.append(submission)
        return history
    def get_student_submissions(self, student_id):
        result = []
        for submission in self.submissions:
            if submission.student_id == student_id:
                result.append(submission)
        return result
    def get_lab_submissions(self, lab_id):
        result = []
        for submission in self.submissions:
            if submission.lab_id == lab_id:
                result.append(submission)
        return result
    def count_accepted_submissions(self, lab_id):
        count = 0
        for submission in self.submissions:
            if (submission.lab_id == lab_id and submission.status == "accepted"):
                count += 1
        return count
    def count_rejected_submissions(self, lab_id):
        count = 0
        for submission in self.submissions:
            if (submission.lab_id == lab_id and submission.status == "rejected"):
                count += 1
        return count
    def count_all_accepted_submissions(self):
        count = 0
        for submission in self.submissions:
            if submission.status == "accepted":
                count += 1
        return count
    def count_all_rejected_submissions(self):
        count = 0
        for submission in self.submissions:
            if submission.status == "rejected":
                count += 1
        return count
    @measure_time
    def get_student_average_score(self, student_id):
        submissions = self.get_student_submissions(student_id)
        if not submissions:
            return 0
        total_score = 0
        for submission in submissions:
            total_score += submission.score
        return (total_score / len(submissions))
    def get_lab_average_score(self, lab_id):
        submissions = self.get_lab_submissions(lab_id)
        if not submissions:
            return 0
        total_score = 0
        for submission in submissions:
            total_score += submission.score
        return (total_score / len(submissions))
    def count_students(self):
        return len(self.students)
    def count_labs(self):
        return len(self.labs)
    def count_submissions(self):
        return len(self.submissions)
    def get_group_students(self, group):
        students = []
        for student in self.students.values():
            if student.group == group:
                students.append(student)
        return students
    def get_missing_submissions(self, lab_id):
        missing = []
        for student in self.students.values():
            if student.is_active:
                submissions = self.get_student_submissions(student.student_id)
                if not any(
                        submission.lab_id == lab_id
                        and submission.status == "accepted"
                        for submission in submissions
                ):
                    missing.append(student)
        return missing
    def get_group_average_score(self, group):
        total_score = 0
        count = 0
        for student in self.get_group_students(group):
            average = self.get_student_average_score(student.student_id)
            total_score += average
            count += 1
        if count == 0:
            return 0
        return (total_score / count)
    def get_student_accepted_score(self, student_id):
        subs = self.get_student_submissions(student_id)
        total_score = 0
        for submission in subs:
            if submission.status == "accepted":
                total_score += submission.score
        return total_score
    def get_student_attempt_count(self, student_id):
        return len(self.get_student_submissions(student_id))
    def get_student_submissions_by_status(self, student_id, status):
        subs = self.get_student_submissions(student_id)
        result = []
        for submission in subs:
            if submission.status == status:
                result.append(submission)
        return result
    def get_student_best_score(self, student_id):
        subs = self.get_student_submissions(student_id)
        if not subs:
            return 0
        best_submission = max(subs, key=lambda submission: submission.score)
        return best_submission.score
    def get_student_average_accepted_score(self, student_id):
        accepted = self.get_student_submissions_by_status(student_id, "accepted")
        all_points = self.get_student_accepted_score(student_id)
        if not accepted:
            return 0
        return all_points/len(accepted)
    def get_score_distribution(self, lab_id):
        lab = self.get_lab(lab_id)
        distribution = {
            "0-49%": 0,
            "50-69%": 0,
            "70-89%": 0,
            "90-100%": 0
        }
        for submission in self.get_lab_submissions(lab_id):
            percentage = submission.score / lab.max_score * 100
            if percentage < 50:
                distribution["0-49%"] += 1
            elif percentage < 70:
                distribution["50-69%"] += 1
            elif percentage < 90:
                distribution["70-89%"] += 1
            else:
                distribution["90-100%"] += 1
        return distribution
    def iter_students(self):
        for student in self.students.values():
            yield student
    def iter_labs(self):
        for lab in self.labs.values():
            yield lab
    def iter_submissions(self):
        for sub in self.submissions:
            yield sub
    def create_snapshot(self):
        return deepcopy({
            "students": self.students,
            "labs": self.labs,
            "submissions": self.submissions
        })
    def restore_snapshot(self, snapshot):
        self.students = deepcopy(snapshot["students"])
        self.labs = deepcopy(snapshot["labs"])
        self.submissions = deepcopy(snapshot["submissions"])
    def undo(self, snapshot):
        self.restore_snapshot(snapshot)
    def get_memory_stats(self):
        return {
            "students": sys.getsizeof(self.students),
            "labs": sys.getsizeof(self.labs),
            "submissions": sys.getsizeof(self.submissions)
        }
