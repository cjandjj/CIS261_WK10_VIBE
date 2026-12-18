# Crystal Jennings
# CIS261
# WK10 VIBE Coding

import os
import sys
import tty
import termios


DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "student_grades.txt")


class ESCPressed(Exception):
    pass


class Student:
    def __init__(self, name, student_id, test1, test2, test3):
        self.name = name
        self.id = student_id
        self.test_scores = [test1, test2, test3]
        self.average = sum(self.test_scores) / 3
        self.grade = calculate_letter_grade(self.average)


def calculate_letter_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def read_key():
    if os.name == "nt":
        import msvcrt

        key = msvcrt.getwch()
        if key == "\x1b":
            raise ESCPressed
        if key in ("\r", "\n"):
            return "\n"
        if key == "\b":
            return "\b"
        return key

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        key = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    if key == "\x1b":
        raise ESCPressed
    if key in ("\r", "\n"):
        return "\n"
    if key in ("\b", "\x7f"):
        return "\b"
    return key


def prompt(message):
    if not sys.stdin.isatty():
        sys.stdout.write(message)
        sys.stdout.flush()
        line = sys.stdin.readline()
        if line == "":
            raise EOFError
        return line.rstrip("\r\n")

    sys.stdout.write(message)
    sys.stdout.flush()
    text = ""
    while True:
        try:
            key = read_key()
        except ESCPressed:
            raise
        if key == "\n":
            sys.stdout.write("\n")
            sys.stdout.flush()
            return text
        if key == "\b":
            if text:
                text = text[:-1]
                sys.stdout.write("\b \b")
                sys.stdout.flush()
        elif key.isprintable():
            text += key
            sys.stdout.write(key)
            sys.stdout.flush()


def prompt_float(message):
    while True:
        try:
            value_text = prompt(message)
            value = float(value_text)
            if not 0 <= value <= 100:
                print("Please enter a score from 0 to 100.")
                continue
            return value
        except ValueError:
            print("Please enter a valid number.")


def add_student(students):
    print("\nAdd a New Student")
    name = prompt("Student name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return
    student_id = prompt("Student ID: ").strip()
    if not student_id:
        print("Student ID cannot be empty.")
        return
    test1 = prompt_float("Test 1 score: ")
    test2 = prompt_float("Test 2 score: ")
    test3 = prompt_float("Test 3 score: ")
    students.append(Student(name, student_id, test1, test2, test3))
    print(f"Student {name} was added successfully.")


def display_students(students):
    print("\nStudent Records")
    if not students:
        print("No student records to display.")
        return

    print(f"{'Name':<20}{'ID':<15}{'Test 1':<10}{'Test 2':<10}{'Test 3':<10}{'Average':<10}{'Grade':<6}")
    print("-" * 81)
    for student in students:
        print(
            f"{student.name:<20}{student.id:<15}"
            f"{student.test_scores[0]:<10.2f}{student.test_scores[1]:<10.2f}"
            f"{student.test_scores[2]:<10.2f}{student.average:<10.2f}{student.grade:<6}"
        )


def display_statistics(students):
    print("\nClass Statistics")
    if not students:
        print("No student records available.")
        return
    averages = [student.average for student in students]
    print(f"Highest average: {max(averages):.2f}")
    print(f"Lowest average:  {min(averages):.2f}")
    print(f"Class average:   {sum(averages) / len(averages):.2f}")


def search_student(students):
    name = prompt("\nEnter student name to search: ").strip()
    matches = [student for student in students if student.name.lower() == name.lower()]
    if not matches:
        print(f"No student found with name '{name}'.")
        return
    for student in matches:
        print(
            f"{student.name} | ID: {student.id} | Tests: "
            f"{student.test_scores[0]:.2f}, {student.test_scores[1]:.2f}, "
            f"{student.test_scores[2]:.2f} | Average: {student.average:.2f} | Grade: {student.grade}"
        )


def save_students(students):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            for student in students:
                fields = [
                    student.name,
                    student.id,
                    f"{student.test_scores[0]:.2f}",
                    f"{student.test_scores[1]:.2f}",
                    f"{student.test_scores[2]:.2f}",
                    f"{student.average:.2f}",
                    student.grade,
                ]
                file.write("|".join(fields) + "\n")
        print(f"Saved {len(students)} student record(s) to {DATA_FILE}.")
    except OSError as error:
        print(f"Error saving student records: {error}")


def load_students():
    students = []
    if not os.path.exists(DATA_FILE):
        print("No saved student records found; starting with an empty list.")
        return students

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.rstrip("\r\n")
                if not line:
                    continue
                fields = line.split("|")
                if len(fields) != 7:
                    print(f"Warning: skipped malformed record on line {line_number}.")
                    continue
                name, student_id = fields[0], fields[1]
                try:
                    test_scores = [float(fields[index]) for index in range(2, 5)]
                    if not all(0 <= score <= 100 for score in test_scores):
                        raise ValueError
                except ValueError:
                    print(f"Warning: skipped invalid scores on line {line_number}.")
                    continue
                students.append(Student(name, student_id, *test_scores))
    except (OSError, UnicodeError) as error:
        print(f"Error loading student records: {error}")
    print(f"Loaded {len(students)} student record(s).")
    return students


def display_menu():
    print("\nStudent Grade Calculator")
    print("1. Add student")
    print("2. Display all students")
    print("3. Display class statistics")
    print("4. Search for a student")
    print("5. Save student records")
    print("Press ESC to exit")


def main():
    print("Student Grade Calculator")
    students = load_students()

    while True:
        display_menu()
        try:
            choice = prompt("Choose an option: ").strip()
        except ESCPressed:
            print("\nExiting program.")
            save_students(students)
            return
        except EOFError:
            print("\nEnd of input; exiting program.")
            save_students(students)
            return

        if choice == "1":
            try:
                add_student(students)
            except ESCPressed:
                print("\nExiting program.")
                save_students(students)
                return
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_statistics(students)
        elif choice == "4":
            try:
                search_student(students)
            except ESCPressed:
                print("\nExiting program.")
                save_students(students)
                return
        elif choice == "5":
            save_students(students)
        else:
            print("Invalid option. Please choose 1-5.")


if __name__ == "__main__":
    main()
