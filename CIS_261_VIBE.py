

import os
import sys

DATA_FILE = "student_grades.txt"


def format_score(score):
    return f"{score:.2f}"


def determine_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def calculate_average(test1, test2, test3):
    return (test1 + test2 + test3) / 3


def load_records(filename=DATA_FILE):
    records = []
    if not os.path.exists(filename):
        return records

    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()
                if not line:
                    continue

                parts = line.split("|")
                if len(parts) != 7:
                    print(f"Warning: Skipping invalid line {line_number} in {filename}.")
                    continue

                name, student_id, test1, test2, test3, average, grade = parts
                try:
                    record = {
                        "name": name,
                        "id": student_id,
                        "test1": float(test1),
                        "test2": float(test2),
                        "test3": float(test3),
                        "average": float(average),
                        "grade": grade,
                    }
                    records.append(record)
                except ValueError:
                    print(f"Warning: Skipping malformed numeric values on line {line_number}.")
    except OSError as err:
        print(f"Error reading {filename}: {err}")

    return records


def save_records(records, filename=DATA_FILE):
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for record in records:
                line = (
                    f"{record['name']}|{record['id']}|{format_score(record['test1'])}|"
                    f"{format_score(record['test2'])}|{format_score(record['test3'])}|"
                    f"{format_score(record['average'])}|{record['grade']}\n"
                )
                file.write(line)
        print(f"Student records saved to {filename}.")
    except OSError as err:
        print(f"Error saving records: {err}")


def get_nonempty_input(prompt_message):
    while True:
        value = input(prompt_message).strip()
        if value:
            return value
        print("Input cannot be blank. Please try again.")


def get_float_input(prompt_message):
    while True:
        user_input = input(prompt_message).strip()
        try:
            value = float(user_input)
            if value < 0 or value > 100:
                print("Please enter a score between 0 and 100.")
                continue
            return value
        except ValueError:
            print("Invalid number. Please enter a numeric score.")


def add_student(records):
    print("\nAdd New Student Record")
    name = get_nonempty_input("Enter student name: ")
    student_id = get_nonempty_input("Enter student ID: ")

    test1 = get_float_input("Enter Test 1 score: ")
    test2 = get_float_input("Enter Test 2 score: ")
    test3 = get_float_input("Enter Test 3 score: ")

    average = calculate_average(test1, test2, test3)
    grade = determine_grade(average)

    record = {
        "name": name,
        "id": student_id,
        "test1": test1,
        "test2": test2,
        "test3": test3,
        "average": average,
        "grade": grade,
    }
    records.append(record)
    print(f"Added {name} with average {format_score(average)} and grade {grade}.")


def display_students(records):
    if not records:
        print("\nNo student records to display.")
        return

    print("\nStudent Records")
    print("=" * 78)
    header = (
        "Name".ljust(20)
        + "ID".ljust(12)
        + "Test 1".rjust(8)
        + "Test 2".rjust(8)
        + "Test 3".rjust(8)
        + "Average".rjust(10)
        + "Grade".rjust(8)
    )
    print(header)
    print("-" * 78)

    for record in records:
        print(
            f"{record['name'][:19].ljust(20)}{record['id'][:11].ljust(12)}"
            f"{format_score(record['test1']).rjust(8)}{format_score(record['test2']).rjust(8)}"
            f"{format_score(record['test3']).rjust(8)}{format_score(record['average']).rjust(10)}"
            f"{record['grade'].rjust(8)}"
        )


def display_statistics(records):
    if not records:
        print("\nNo student records available for statistics.")
        return

    averages = [record["average"] for record in records]
    highest = max(averages)
    lowest = min(averages)
    class_average = sum(averages) / len(averages)

    print("\nClass Statistics")
    print("=" * 30)
    print(f"Highest average: {format_score(highest)}")
    print(f"Lowest average: {format_score(lowest)}")
    print(f"Class average:   {format_score(class_average)}")


def search_student(records):
    if not records:
        print("\nNo student records available for searching.")
        return

    name_search = get_nonempty_input("Enter student name to search: ").lower()
    found = [record for record in records if name_search in record["name"].lower()]

    if not found:
        print(f"No students found matching '{name_search}'.")
        return

    print(f"\nFound {len(found)} matching student(s):")
    display_students(found)


def read_menu_choice():
    prompt = (
        "\nMenu:\n"
        "1 - Add student record\n"
        "2 - Display all student records\n"
        "3 - Display class statistics\n"
        "4 - Search student by name\n"
        "5 - Save records now\n"
        "ESC - Exit program\n"
        "Enter choice: "
    )

    if os.name == "nt":
        try:
            import msvcrt
            print(prompt, end="", flush=True)
            while True:
                key = msvcrt.getch()
                if key == b"\x1b":
                    return "esc"
                if key in {b"1", b"2", b"3", b"4", b"5"}:
                    print(key.decode())
                    return key.decode()
        except ImportError:
            pass

    choice = input(prompt).strip().lower()
    if choice == "esc":
        return "esc"
    return choice


def main():
    print("Student Grade Calculator")
    print("This program stores student scores, computes averages, and saves records.")

    records = load_records()
    if records:
        print(f"Loaded {len(records)} record(s) from {DATA_FILE}.")
    else:
        print("No existing records found. A new file will be created when you save.")

    while True:
        choice = read_menu_choice()
        if choice in {"esc", "q", "exit"}:
            save_records(records)
            print("Exiting program. Goodbye!")
            break
        if choice == "1":
            add_student(records)
        elif choice == "2":
            display_students(records)
        elif choice == "3":
            display_statistics(records)
        elif choice == "4":
            search_student(records)
        elif choice == "5":
            save_records(records)
        else:
            print("Invalid choice. Please select 1-5 or press ESC to exit.")


if __name__ == "__main__":
    main()

