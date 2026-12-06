from datetime import date, datetime

class Student:
    def __init__(self, student_id, full_name, group):
        if not student_id or " " in student_id:
            raise ValueError("Некорректный ID студента")
        if not full_name.strip():
            raise ValueError("Имя студента не может быть пустым")
        if not group.strip():
            raise ValueError("Группа студента не может быть пустой")
        self.student_id = student_id
        self.full_name = full_name.strip()
        self.group = group
        self.registration_date = date.today()
        self.is_active = True
    def deactivate(self):
        self.is_active = False
    def activate(self):
        self.is_active = True

class Lab:
    def __init__(self, lab_id, title, description, max_score, deadline, tags):
        if not lab_id or " " in lab_id:
            raise ValueError("Некорректный ID лабораторной")
        if not title.strip():
            raise ValueError("Название лабораторной не может быть пустым")
        if max_score <= 0:
            raise ValueError("Максимальный балл должен быть положительным")
        if not description.strip():
            raise ValueError("Описание лабораторной не может быть пустым")
        self.tags = {tag.strip().lower() for tag in tags if tag.strip()}
        self.lab_id = lab_id
        self.title = title.strip()
        self.description = description
        self.max_score = max_score
        self.deadline = deadline

class Submission:
    def __init__(self, student_id, lab_id, attempt, score, comment=""):
        if not student_id or not lab_id:
            raise ValueError("ID студента и лабораторной обязательны")
        if attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным")
        if score < 0:
            raise ValueError("Баллы не могут быть отрицательными")
        self.student_id = student_id
        self.lab_id = lab_id
        self.attempt = attempt
        self.score = score
        self.submitted_at = datetime.now()
        self.comment = comment
        self.status = "submitted"
    def accept(self):
        self.status = "accepted"
    def reject(self):
        self.status = "rejected"
