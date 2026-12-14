# Donald Boykin
# CIS261
# WK10 VIBE CODING

import os
import sys
from typing import TypedDict


DATA_FILE = "student_grades.txt"


class StudentRecord(TypedDict):
    name: str
    id: str
    test1: float
    test2: float
    test3: float
    average: float
    grade: str


def calculate_average(test1: float, test2: float, test3: float) -> float:
    return (test1 + test2 + test3) / 3


def calculate_grade(average: float) -> str:
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def make_student(name: str, student_id: str, scores: tuple[float, float, float]) -> StudentRecord:
    average = calculate_average(*scores)
    return {
        "name": name,
        "id": student_id,
        "test1": scores[0],
        "test2": scores[1],
        "test3": scores[2],
        "average": average,
        "grade": calculate_grade(average),
    }


def prompt_text(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be blank.")
        elif "|" in value or "\n" in value or "\r" in value:
            print("Please do not use the | character or line breaks.")
        else:
            return value


def prompt_score(test_number: int) -> float:
    while True:
        value = input(f"Enter Test {test_number} score (0-100): ").strip()
        try:
            score = float(value)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if 0 <= score <= 100:
            return score
        print("Scores must be between 0 and 100.")


def add_student(students: list[StudentRecord]) -> None:
    print("\nAdd a Student")
    name = prompt_text("Student name: ")
    student_id = prompt_text("Student ID: ")
    scores = (prompt_score(1), prompt_score(2), prompt_score(3))
    student = make_student(name, student_id, scores)
    students.append(student)
    print(f"Added {student['name']} with an average of {student['average']:.2f} "
          f"and grade {student['grade']}.")


def display_students(students: list[StudentRecord]) -> None:
    if not students:
        print("\nNo student records to display.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    widths = (
        max(len(headers[0]), *(len(student["name"]) for student in students)),
        max(len(headers[1]), *(len(student["id"]) for student in students)),
        7, 7, 7, 8, 5,
    )
    print()
    print(" | ".join(header.ljust(width) for header, width in zip(headers, widths)))
    print("-+-".join("-" * width for width in widths))
    for student in students:
        values = (
            student["name"],
            student["id"],
            f"{student['test1']:.2f}",
            f"{student['test2']:.2f}",
            f"{student['test3']:.2f}",
            f"{student['average']:.2f}",
            student["grade"],
        )
        print(" | ".join(value.ljust(width) for value, width in zip(values, widths)))


def display_statistics(students: list[StudentRecord]) -> None:
    if not students:
        print("\nNo student records are available for statistics.")
        return

    highest = max(student["average"] for student in students)
    lowest = min(student["average"] for student in students)
    class_average = sum(student["average"] for student in students) / len(students)
    top_students = ", ".join(
        student["name"] for student in students if student["average"] == highest
    )
    lowest_students = ", ".join(
        student["name"] for student in students if student["average"] == lowest
    )

    print("\nClass Statistics")
    print(f"Highest average: {highest:.2f} ({top_students})")
    print(f"Lowest average:  {lowest:.2f} ({lowest_students})")
    print(f"Class average:   {class_average:.2f}")


def search_students(students: list[StudentRecord]) -> None:
    if not students:
        print("\nNo student records are available to search.")
        return

    search_name = prompt_text("\nEnter the student's name to search for: ")
    normalized_name = search_name.casefold()
    matches = [
        student for student in students
        if student["name"].casefold() == normalized_name
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No student named '{search_name}' was found.")


def load_students() -> list[StudentRecord]:
    students: list[StudentRecord] = []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping malformed record on line {line_number}.")
                    continue
                name, student_id = fields[0].strip(), fields[1].strip()
                try:
                    scores = (float(fields[2]), float(fields[3]), float(fields[4]))
                    float(fields[5])
                    if fields[6] not in {"A", "B", "C", "D", "F"}:
                        raise ValueError("Invalid grade")
                    if not name or not student_id or "|" in name or "|" in student_id:
                        raise ValueError("Invalid name or student ID")
                    if not all(0 <= score <= 100 for score in scores):
                        raise ValueError("Score out of range")
                except ValueError:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue
                students.append(make_student(name, student_id, scores))
    except FileNotFoundError:
        print(f"No saved records found; starting with an empty class. ({DATA_FILE})")
    except OSError as error:
        print(f"Could not load {DATA_FILE}: {error}")
    else:
        print(f"Loaded {len(students)} student record(s) from {DATA_FILE}.")
    return students


def save_students(students: list[StudentRecord]) -> bool:
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|"
                    f"{student['test1']:.2f}|{student['test2']:.2f}|"
                    f"{student['test3']:.2f}|{student['average']:.2f}|"
                    f"{student['grade']}\n"
                )
    except OSError as error:
        print(f"Could not save {DATA_FILE}: {error}")
        return False
    print(f"Saved {len(students)} student record(s) to {DATA_FILE}.")
    return True


def read_menu_choice() -> str:
    print("\n1. Add a student")
    print("2. Display all students")
    print("3. Show class statistics")
    print("4. Search by student name")
    print("5. Save records")
    print("Press ESC to save and exit.")
    print("Choose an option: ", end="", flush=True)

    if os.name == "nt":
        import msvcrt

        key = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        old_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            key = sys.stdin.read(1)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, old_settings)
    print()
    return key


def main() -> None:
    students = load_students()
    while True:
        choice = read_menu_choice()
        if choice == "\x1b":
            save_students(students)
            print("Goodbye!")
            break
        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_statistics(students)
        elif choice == "4":
            search_students(students)
        elif choice == "5":
            save_students(students)
        else:
            print("Invalid choice. Press 1-5 or ESC.")


if __name__ == "__main__":
    main()