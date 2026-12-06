import shlex
from datetime import date
from .services import Course
from .models import Student, Lab
from .storage import (
    save_course, load_course, export_csv, import_labs_csv,
    import_submissions_csv, import_csv
)
import logging
import tracemalloc
import sys

logging.basicConfig(
    filename="course_tracker.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

def main():
    try:
        course = load_course("course.json")
        print("Данные успешно загружены.")
    except FileNotFoundError:
        course = Course()
        print("Создан новый курс.")
    tracemalloc.start()
    print("CourseTracker is launched")
    print("Введите help для просмотра команд.")
    snapshots = []
    saved_snapshots = []
    while True:
        command = input("course-tracker> ")
        parts = shlex.split(command)
        if not parts:
            continue
        if (
            (len(parts) >= 2 and parts[:2] in [
                ["student", "add"],
                ["student", "activate"],
                ["student", "deactivate"],
                ["lab", "add"],
                ["import", "csv"],
                ["import", "labs"],
                ["import", "submissions"]
            ])
            or parts[0] in ["submit", "accept", "reject"]
        ):
            snapshots.append(course.create_snapshot())
        elif parts[0] == "save":
            save_course(course, "course.json")
            print("Данные успешно сохранены.")
        elif parts[0] == "exit":
            print("Завершение работы.")
            break
        elif parts[:2] == ["student", "add"]:
            student_id = parts[2]
            full_name = parts[3]
            group = parts[4]
            student = Student(student_id, full_name, group)
            course.add_student(student)
            save_course(course, "course.json")
            logging.info("Добавлен студент: %s", student_id)
            print("Студент успешно добавлен.")
        elif parts[:2] == ["student", "list"]:
            students = sorted(
                course.iter_students(),
                key=lambda student: (
                    student.full_name.lower(),
                    student.group,
                    student.student_id
                )
            )
            for student in students:
                status = "активен" if student.is_active else "неактивен"
                print(
                    student.student_id,
                    student.full_name,
                    student.group,
                    status
                )
        elif parts[:2] == ["student", "show"]:
            if len(parts) < 3:
                print("Укажите ID студента.")
            else:
                student_id = parts[2]
                try:
                    student = course.get_student(student_id)
                    print("ID:", student.student_id)
                    print("Имя:", student.full_name)
                    print("Группа:", student.group)
                    print("Дата регистрации:", student.registration_date)
                    print("Активен:", student.is_active)
                except ValueError:
                    print("Студент не найден.")
        elif parts[:2] == ["student", "search"]:
            query = " ".join(parts[2:])
            students = course.find_students(query)
            if not students:
                print("Студенты не найдены.")
            else:
                for student in students:
                    print(
                        student.student_id,
                        student.full_name,
                        student.group
                    )
        elif parts[:2] == ["student", "deactivate"]:
            student_id = parts[2]
            student = course.get_student(student_id)
            student.deactivate()
            save_course(course, "course.json")
            print("Студент деактивирован.")
        elif parts[:2] == ["student", "activate"]:
            student_id = parts[2]
            student = course.get_student(student_id)
            student.activate()
            save_course(course, "course.json")
            print("Студент активирован.")
        elif parts[:2] == ["lab", "add"]:
            lab_id = parts[2]
            title = parts[3]
            max_score = float(parts[4])
            deadline = date.fromisoformat(parts[5])
            tags = [
                tag.strip().lower()
                for tag in parts[6].split(",")
                if tag.strip()
            ]
            lab = Lab(
                lab_id,
                title,
                "Описание лабораторной работы",
                max_score,
                deadline,
                tags
            )
            course.add_lab(lab)
            save_course(course, "course.json")
            logging.info("Добавлена лабораторная: %s", lab_id)
            print("Лабораторная работа успешно добавлена.")
        elif parts[:2] == ["lab", "list"]:
            labs = sorted(
                course.iter_labs(),
                key=lambda lab: (lab.title.lower(), lab.lab_id)
            )
            for lab in labs:
                print(lab.lab_id, lab.title, lab.max_score, lab.deadline)
                print("Теги:", ", ".join(sorted(lab.tags)))
        elif parts[:2] == ["lab", "show"]:
            lab_id = parts[2]
            lab = course.get_lab(lab_id)
            print("ID:", lab.lab_id)
            print("Название:", lab.title)
            print("Описание:", lab.description)
            print("Максимальный балл:", lab.max_score)
            print("Дедлайн:", lab.deadline)
            print("Теги:", ", ".join(sorted(lab.tags)))
        elif parts[:2] == ["lab", "search"]:
            query = " ".join(parts[2:]).lower()
            found_labs = []
            for lab in course.iter_labs():
                if (
                        query in lab.title.lower()
                        or query in lab.description.lower()
                        or any(query in tag.lower() for tag in lab.tags)
                ):
                    found_labs.append(lab)
            if not found_labs:
                print("Лабораторные работы не найдены.")
            else:
                for lab in found_labs:
                    print(lab.lab_id, lab.title)
        elif parts[0] == "submit":
            student_id = parts[1]
            lab_id = parts[2]
            score = float(parts[3])
            comment = " ".join(parts[4:]) if len(parts) > 4 else ""
            submission = course.submit(
                student_id,
                lab_id,
                score,
                comment
            )
            save_course(course, "course.json")
            logging.info(
                "Отправлена работа: студент %s, лабораторная %s",
                student_id,
                lab_id
            )
            print("Работа успешно отправлена.")
            print("Номер попытки:", submission.attempt)
        elif parts[0] == "history":
            student_id = parts[1]
            lab_id = parts[2]
            submissions = course.get_submission_history(student_id, lab_id)
            if not submissions:
                print("История попыток пуста.")
            else:
                for submission in submissions:
                    print(
                        "Попытка:", submission.attempt,
                        "| Балл:", submission.score,
                        "| Статус:", submission.status,
                        "| Комментарий:", submission.comment
                    )
        elif parts[0] == "accept":
            student_id = parts[1]
            lab_id = parts[2]
            attempt = int(parts[3])
            course.accept_submission(student_id, lab_id, attempt)
            save_course(course, "course.json")
            print("Работа принята.")
        elif parts[0] == "reject":
            student_id = parts[1]
            lab_id = parts[2]
            attempt = int(parts[3])
            course.reject_submission(student_id, lab_id, attempt)
            save_course(course, "course.json")
            print("Работа отклонена.")
        elif parts[:2] == ["report", "students"]:
            print("Всего студентов:", course.count_students())
            print("Всего лабораторных:", course.count_labs())
            print("Всего попыток:", course.count_submissions())
            print("Принятых попыток:", course.count_all_accepted_submissions())
            print("Отклонённых попыток:", course.count_all_rejected_submissions())
        elif parts[:2] == ["report", "student"]:
            student_id = parts[2]
            student = course.get_student(student_id)

            print("Студент:", student.full_name)
            print("Группа:", student.group)
            print("Активен:", student.is_active)
            print("Всего попыток:", course.get_student_attempt_count(student_id))
            print("Принятых попыток:", len(
                course.get_student_submissions_by_status(student_id, "accepted")
            ))
            print("Отклонённых попыток:", len(
                course.get_student_submissions_by_status(student_id, "rejected")
            ))
            print("Средний балл:", course.get_student_average_score(student_id))
        elif parts[:2] == ["report", "lab"]:
            lab_id = parts[2]
            lab = course.get_lab(lab_id)
            print("Лабораторная работа:", lab.title)
            print("Максимальный балл:", lab.max_score)
            print("Всего попыток:", len(course.get_lab_submissions(lab_id)))
            print("Принятых попыток:", course.count_accepted_submissions(lab_id))
            print("Отклонённых попыток:", course.count_rejected_submissions(lab_id))
            print("Средний балл:", course.get_lab_average_score(lab_id))
        elif parts[:2] == ["report", "group"]:
            group_name = " ".join(parts[2:])
            students = course.get_group_students(group_name)
            if not students:
                print("В этой группе нет студентов.")
            else:
                print("Группа:", group_name)
                print("Количество студентов:", len(students))
                for student in students:
                    print(
                        student.student_id,
                        student.full_name,
                        "| Попыток:",
                        course.get_student_attempt_count(student.student_id),
                        "| Средний балл:",
                        course.get_student_average_score(student.student_id)
                    )
        elif parts[0] == "top":
            limit = int(parts[1])
            students = list(course.iter_students())
            students.sort(
                key=lambda student: course.get_student_average_accepted_score(
                    student.student_id
                ),
                reverse=True
            )
            previous_score = None
            position = 0
            for index, student in enumerate(students[:limit], start=1):
                average = course.get_student_average_accepted_score(
                    student.student_id
                )
                if average != previous_score:
                    position = index
                print(position, student.full_name, "| Средний принятый балл:", average)
                previous_score = average
        elif parts[:2] == ["report", "missing"]:
            lab_id = parts[2]
            missing_students = course.get_missing_submissions(lab_id)
            if not missing_students:
                print("Все студенты сдали эту лабораторную.")
            else:
                print("Не сдали лабораторную:")
                for student in missing_students:
                    print(student.student_id, student.full_name, student.group)
        elif parts[:2] == ["report", "distribution"]:
            lab_id = parts[2]
            distribution = course.get_score_distribution(lab_id)
            print("Распределение баллов:", lab_id)
            for score_range, count in distribution.items():
                print(score_range, ":", count)
        elif parts[:2] == ["export", "csv"]:
            filename = parts[2]
            export_csv(course, filename)
            print("Данные успешно экспортированы в", filename)
        elif parts[:2] == ["export", "json"]:
            if len(parts) < 3:
                print("Укажите имя файла. Например: export json backup.json")
            else:
                filename = parts[2]
                save_course(course, filename)
                print("Данные экспортированы в", filename)
        elif parts[:2] == ["import", "json"]:
            if len(parts) < 3:
                print("Укажите имя файла. Например: import json backup.json")
            else:
                filename = parts[2]
                try:
                    loaded_course = load_course(filename)
                    snapshots.append(course.create_snapshot())
                    course = loaded_course
                    print("Данные успешно импортированы из", filename)
                except (FileNotFoundError, ValueError, KeyError) as error:
                    print("Ошибка импорта:", error)
        elif parts[:2] == ["import", "csv"]:
            if len(parts) < 3:
                print("Укажите имя файла.")
            else:
                filename = parts[2]
                try:
                    imported, errors = import_csv(course, filename)
                    print("Импортировано записей:", imported)
                    print("Ошибок:", len(errors))
                    for error in errors:
                        print(error)
                    save_course(course, "course.json")
                except FileNotFoundError:
                    print("Файл не найден.")
        elif parts[:2] == ["import", "labs"]:
            filename = parts[2]
            imported, errors = import_labs_csv(course, filename)
            print("Импортировано лабораторных:", imported)
            for error in errors:
                print(error)
            save_course(course, "course.json")
        elif parts[:2] == ["import", "submissions"]:
            filename = parts[2]
            imported, errors = import_submissions_csv(course, filename)
            print("Импортировано попыток:", imported)
            for error in errors:
                print(error)
            save_course(course, "course.json")
        elif parts[0] == "memory":
            stats = course.get_memory_stats()
            for name, size in stats.items():
                print(name, ":", size, "байт")
            current, peak = tracemalloc.get_traced_memory()
            print("Текущее использование:", current, "байт")
            print("Пиковое использование:", peak, "байт")
        elif parts[:2] == ["memory", "profile"]:
            tracemalloc.start()
            students_list = list(course.iter_students())
            list_current, list_peak = tracemalloc.get_traced_memory()
            list_size = sys.getsizeof(students_list)
            del students_list
            tracemalloc.reset_peak()
            students_generator = course.iter_students()
            for student in students_generator:
                pass
            generator_current, generator_peak = tracemalloc.get_traced_memory()
            generator_size = sys.getsizeof(students_generator)
            print("Список:")
            print("Размер:", list_size, "байт")
            print("Пиковая память:", list_peak, "байт")
            print("Генератор:")
            print("Размер:", generator_size, "байт")
            print("Пиковая память:", generator_peak, "байт")
        elif parts[:2] == ["snapshot", "create"]:
            if len(parts) < 3:
                print("Укажите название снимка.")
            else:
                name = parts[2]
                saved_snapshots.append((name, course.create_snapshot()))
                print("Снимок создан:", name)
        elif parts[:2] == ["snapshot", "restore"]:
            if len(parts) < 3:
                print("Укажите название снимка.")
            else:
                name = parts[2]
                found = False
                for snapshot_name, snapshot in reversed(saved_snapshots):
                    if snapshot_name == name:
                        course.restore_snapshot(snapshot)
                        save_course(course, "course.json")
                        print("Состояние восстановлено:", name)
                        found = True
                        break
                if not found:
                    print("Снимок не найден.")
        elif parts[0] == "undo":
            if snapshots:
                course.undo(snapshots.pop())
                save_course(course, "course.json")
                print("Последнее изменение отменено.")
            else:
                print("Нет изменений для отмены.")

        elif parts[0] == "help":
            print("""
            ДОСТУПНЫЕ КОМАНДЫ

            СТУДЕНТЫ:
            student add ID "Имя" Группа
            student list
            student show ID
            student search ЗАПРОС
            student activate ID
            student deactivate ID

            ЛАБОРАТОРНЫЕ:
            lab add ID "Название" points yyyy-mm-dd tags
            lab list
            lab show ID
            lab search ЗАПРОС

            РАБОТА С ЗАДАНИЯМИ:
            submit STUDENT_ID LAB_ID БАЛЛЫ
            accept STUDENT_ID LAB_ID ATTEMPT
            reject STUDENT_ID LAB_ID ATTEMPT
            history STUDENT_ID LAB_ID

            ОТЧЁТЫ:
            report students
            report student STUDENT_ID
            report lab LAB_ID
            report group GROUP
            top N
            report missing LAB_ID
            report distribution LAB_ID

            ИМПОРТ И ЭКСПОРТ:
            import csv FILE
            import labs FILE
            import submissions FILE
            export csv FILE
            export json FILE

            СОХРАНЕНИЕ:
            save
            undo
            snapshot create NAME
            snapshot restore NAME

            ПАМЯТЬ:
            memory
            memory profile

            ОБЩИЕ:
            help
            exit
            """)
        else:
            print("Неизвестная команда.")
