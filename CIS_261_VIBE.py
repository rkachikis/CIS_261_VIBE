#CIS 261
#Ryan Kachikis
#Week 10


from dataclasses import dataclass, field
from pathlib import Path
import os
import sys
from typing import List, Optional

DATA_FILE = Path(__file__).resolve().with_name("student_grades.txt")
SEPARATOR = "|"
MIN_SCORE = 0.0
MAX_SCORE = 100.0
DELETE_ALL_ACCESS_CODE = "DELETEALL"


@dataclass
class StudentRecord:
    name: str
    student_id: str
    test1: float
    test2: float
    test3: float
    average: float = field(init=False)
    grade: str = field(init=False)

    def __post_init__(self):
        self.recalculate()

    def recalculate(self) -> None:
        self.average = calculate_average(self.test1, self.test2, self.test3)
        self.grade = determine_grade(self.average)

    def to_line(self) -> str:
        return SEPARATOR.join(
            [
                self.name,
                self.student_id,
                format_score(self.test1),
                format_score(self.test2),
                format_score(self.test3),
                format_score(self.average),
                self.grade,
            ]
        )

    @classmethod
    def from_line(cls, line: str, line_number: int) -> Optional["StudentRecord"]:
        line = line.strip()
        if not line or line.startswith("#"):
            return None

        parts = [part.strip() for part in line.split(SEPARATOR)]
        if len(parts) not in {6, 7}:
            raise ValueError(f"Invalid format on line {line_number}")

        name, student_id, test1_text, test2_text, test3_text = parts[:5]
        try:
            test1 = float(test1_text)
            test2 = float(test2_text)
            test3 = float(test3_text)
        except ValueError as exc:
            raise ValueError(f"Invalid scores on line {line_number}") from exc

        record = cls(name=name, student_id=student_id, test1=test1, test2=test2, test3=test3)
        return record


def format_score(score: float) -> str:
    return f"{score:.2f}"


def determine_grade(average: float) -> str:
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def calculate_average(test1: float, test2: float, test3: float) -> float:
    return (test1 + test2 + test3) / 3


def load_records(filename: Path = DATA_FILE) -> List[StudentRecord]:
    records: List[StudentRecord] = []
    if not filename.exists():
        return records

    try:
        with filename.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                try:
                    record = StudentRecord.from_line(line, line_number)
                    if record:
                        records.append(record)
                except ValueError as error:
                    print(f"Warning: {error}")
    except OSError as err:
        print(f"Error reading {filename}: {err}")

    return records


def save_records(records: List[StudentRecord], filename: Path = DATA_FILE) -> None:
    try:
        with filename.open("w", encoding="utf-8") as file:
            for record in records:
                file.write(record.to_line() + "\n")
        print(f"Student records saved to {filename}.")
    except OSError as err:
        print(f"Error saving records: {err}")


def get_nonempty_input(prompt_message: str) -> str:
    while True:
        value = input(prompt_message).strip()
        if value:
            return value
        print("Input cannot be blank. Please try again.")


def get_score_input(prompt_message: str, default: Optional[float] = None) -> float:
    while True:
        raw_value = input(prompt_message).strip()
        if raw_value == "" and default is not None:
            return default
        try:
            value = float(raw_value)
            if value < MIN_SCORE or value > MAX_SCORE:
                print(f"Please enter a score between {MIN_SCORE} and {MAX_SCORE}.")
                continue
            return value
        except ValueError:
            print("Invalid number. Please enter a numeric score.")


def find_records(records: List[StudentRecord], query: str) -> List[StudentRecord]:
    query = query.lower()
    return [record for record in records if query in record.name.lower() or query == record.student_id.lower()]


def choose_record(records: List[StudentRecord], prompt_message: str) -> Optional[StudentRecord]:
    if not records:
        print("No records available.")
        return None

    query = get_nonempty_input(prompt_message)
    matches = find_records(records, query)
    if not matches:
        print(f"No records found for '{query}'.")
        return None
    if len(matches) == 1:
        return matches[0]

    print(f"Found {len(matches)} records:")
    for index, record in enumerate(matches, start=1):
        print(f"{index}. {record.name} ({record.student_id}) - Avg {format_score(record.average)} {record.grade}")

    while True:
        selection = input("Select a number from the list, or press Enter to cancel: ").strip()
        if selection == "":
            return None
        if selection.isdigit():
            index = int(selection)
            if 1 <= index <= len(matches):
                return matches[index - 1]
        print("Invalid selection. Enter a valid number or blank to cancel.")


def is_unique_id(records: List[StudentRecord], student_id: str, current_record: Optional[StudentRecord] = None) -> bool:
    student_id = student_id.lower()
    for record in records:
        if record.student_id.lower() == student_id and record is not current_record:
            return False
    return True


def add_student(records: List[StudentRecord]) -> bool:
    print("\nAdd New Student Record")
    name = get_nonempty_input("Enter student name: ")
    while True:
        student_id = get_nonempty_input("Enter student ID: ")
        if is_unique_id(records, student_id):
            break
        print("That student ID already exists. Please enter a unique ID.")

    test1 = get_score_input("Enter Test 1 score: ")
    test2 = get_score_input("Enter Test 2 score: ")
    test3 = get_score_input("Enter Test 3 score: ")

    record = StudentRecord(name=name, student_id=student_id, test1=test1, test2=test2, test3=test3)
    records.append(record)
    print(f"Added {record.name} with average {format_score(record.average)} and grade {record.grade}.")
    return True


def edit_student(records: List[StudentRecord]) -> bool:
    if not records:
        print("\nNo student records available to edit.")
        return False

    print("\nEdit Student Record")
    record = choose_record(records, "Enter student name or ID to edit: ")
    if record is None:
        return False

    print(f"Editing {record.name} ({record.student_id}). Leave input blank to keep current value.")
    new_name = input(f"Name [{record.name}]: ").strip() or record.name
    while True:
        new_id = input(f"Student ID [{record.student_id}]: ").strip() or record.student_id
        if is_unique_id(records, new_id, current_record=record):
            break
        print("That student ID already exists. Please enter a unique ID.")

    new_test1 = get_score_input(f"Test 1 [{format_score(record.test1)}]: ", default=record.test1)
    new_test2 = get_score_input(f"Test 2 [{format_score(record.test2)}]: ", default=record.test2)
    new_test3 = get_score_input(f"Test 3 [{format_score(record.test3)}]: ", default=record.test3)

    record.name = new_name
    record.student_id = new_id
    record.test1 = new_test1
    record.test2 = new_test2
    record.test3 = new_test3
    record.recalculate()

    print(f"Updated {record.name}: average {format_score(record.average)}, grade {record.grade}.")
    return True


def delete_student(records: List[StudentRecord]) -> bool:
    if not records:
        print("\nNo student records available to delete.")
        return False

    print("\nDelete Student Record")
    record = choose_record(records, "Enter student name or ID to delete: ")
    if record is None:
        return False

    confirm = input(f"Delete {record.name} ({record.student_id})? Type YES to confirm: ").strip()
    if confirm == "YES":
        records.remove(record)
        print(f"Deleted {record.name}.")
        return True

    print("Deletion canceled.")
    return False


def delete_all_records(records: List[StudentRecord]) -> bool:
    if not records:
        print("\nNo student records available to delete.")
        return False

    print("\nDelete All Student Records")
    code = input("Enter access code to delete all records: ").strip()
    if code.upper() != DELETE_ALL_ACCESS_CODE:
        print("Access denied. Invalid access code.")
        return False

    confirm = input(f"Delete all {len(records)} student records? Type YES to confirm: ").strip()
    if confirm == "YES":
        records.clear()
        print("All student records have been deleted.")
        return True

    print("Deletion canceled.")
    return False


def display_students(records: List[StudentRecord]) -> None:
    if not records:
        print("\nNo student records to display.")
        return

    print("\nStudent Records")
    print("=" * 86)
    header = (
        "Name".ljust(22)
        + "ID".ljust(14)
        + "Test 1".rjust(8)
        + "Test 2".rjust(8)
        + "Test 3".rjust(8)
        + "Average".rjust(10)
        + "Grade".rjust(8)
    )
    print(header)
    print("-" * 86)

    for record in sorted(records, key=lambda item: item.name.lower()):
        print(
            f"{record.name[:21].ljust(22)}{record.student_id[:13].ljust(14)}"
            f"{format_score(record.test1).rjust(8)}{format_score(record.test2).rjust(8)}"
            f"{format_score(record.test3).rjust(8)}{format_score(record.average).rjust(10)}"
            f"{record.grade.rjust(8)}"
        )


def display_statistics(records: List[StudentRecord]) -> None:
    if not records:
        print("\nNo student records available for statistics.")
        return

    averages = [record.average for record in records]
    highest = max(averages)
    lowest = min(averages)
    class_average = sum(averages) / len(averages)
    distribution = {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0}
    for record in records:
        distribution[record.grade] = distribution.get(record.grade, 0) + 1

    print("\nClass Statistics")
    print("=" * 30)
    print(f"Students:         {len(records)}")
    print(f"Highest average:  {format_score(highest)}")
    print(f"Lowest average:   {format_score(lowest)}")
    print(f"Class average:    {format_score(class_average)}")
    print("Grade distribution:")
    for grade in ["A", "B", "C", "D", "F"]:
        print(f"  {grade}: {distribution[grade]}")


def search_student(records: List[StudentRecord]) -> None:
    if not records:
        print("\nNo student records available for searching.")
        return

    query = get_nonempty_input("Enter student name or ID to search: ")
    found = find_records(records, query)
    if not found:
        print(f"No students found matching '{query}'.")
        return

    print(f"\nFound {len(found)} matching student(s):")
    display_students(found)


def read_menu_choice() -> str:
    prompt = (
        "\nMenu:\n"
        "1 - Add student record\n"
        "2 - Display all student records\n"
        "3 - Search student\n"
        "4 - Edit student record\n"
        "5 - Delete student record\n"
        "6 - Delete all student records\n"
        "7 - Display class statistics\n"
        "8 - Save records now\n"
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
                if key in {b"1", b"2", b"3", b"4", b"5", b"6", b"7"}:
                    print(key.decode())
                    return key.decode()
        except ImportError:
            pass

    choice = input(prompt).strip().lower()
    if choice == "esc":
        return "esc"
    return choice


def main() -> None:
    print("Student Grade Calculator")
    print("This program stores student scores, computes averages, and saves records.")

    data_file = DATA_FILE
    if len(sys.argv) > 1:
        data_file = Path(sys.argv[1]).resolve()
        print(f"Using data file: {data_file}")

    records = load_records(data_file)
    if records:
        print(f"Loaded {len(records)} record(s) from {data_file}.")
    else:
        print("No existing records found. A new file will be created when you save.")

    changed = False
    while True:
        choice = read_menu_choice()
        if choice in {"esc", "q", "exit"}:
            if changed:
                save_records(records, data_file)
            print("Exiting program. Goodbye!")
            break
        if choice == "1":
            if add_student(records):
                changed = True
        elif choice == "2":
            display_students(records)
        elif choice == "3":
            search_student(records)
        elif choice == "4":
            if edit_student(records):
                changed = True
        elif choice == "5":
            if delete_student(records):
                changed = True
        elif choice == "6":
            if delete_all_records(records):
                changed = True
        elif choice == "7":
            display_statistics(records)
        elif choice == "8":
            save_records(records, data_file)
            changed = False
        else:
            print("Invalid choice. Please select 1-7 or press ESC to exit.")


if __name__ == "__main__":
    main()

