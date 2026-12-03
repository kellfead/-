import json
from pathlib import Path

JSON_PATH = Path(__file__).parent / "students.json"


def load_students(path: Path = JSON_PATH) -> list[dict]:
    # 1. Прочитать JSON-файл средствами Python
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_students(students: list[dict], path: Path = JSON_PATH) -> None:
    # 6. Сохранить обновлённые данные в JSON-файл
    with path.open("w", encoding="utf-8") as file:
        json.dump(students, file, ensure_ascii=False, indent=4)


def print_all_students(students: list[dict]) -> None:
    # 2. Вывести список всех студентов
    print("=== Список всех студентов ===")
    for s in students:
        print(
            f"ID: {s['id']} | Ф. И. О.: {s['full_name']} | "
            f"Возраст: {s['age']} | Группа: {s['group']} | Средний балл: {s['average_grade']}"
        )


def print_adults(students: list[dict], min_age: int = 18) -> list[dict]:
    # 3. Найти студентов старше 18 лет
    adults = [s for s in students if s["age"] > min_age]
    print(f"\n=== Студенты старше {min_age} лет ===")
    for s in adults:
        print(f"ID: {s['id']} | {s['full_name']} ({s['age']} лет, группа {s['group']})")
    return adults


def print_top_student(students: list[dict]) -> dict | None:
    # 4. Найти студента с максимальным средним баллом
    if not students:
        print("\nСписок студентов пуст.")
        return None
    top_student = max(students, key=lambda s: s["average_grade"])
    print("\n=== Студент с максимальным средним баллом ===")
    print(
        f"{top_student['full_name']} (ID: {top_student['id']}, группа {top_student['group']}) "
        f"— средний балл: {top_student['average_grade']}"
    )
    return top_student


def add_student(students: list[dict], new_student: dict) -> list[dict]:
    # 5. Добавить нового студента
    students.append(new_student)
    print(f"\nДобавлен новый студент: {new_student['full_name']} (ID: {new_student['id']})")
    return students


def main() -> None:
    students = load_students()
    print_all_students(students)
    print_adults(students, min_age=18)
    print_top_student(students)

    next_id = max((s["id"] for s in students), default=0) + 1
    new_student = {
        "id": next_id,
        "full_name": "Соколова Мария Дмитриевна",
        "age": 19,
        "group": "ИС-24",
        "average_grade": 4.95,
    }
    add_student(students, new_student)
    save_students(students)
    print("\nОбновлённые данные сохранены в students.json.")


if __name__ == "__main__":
    main()
