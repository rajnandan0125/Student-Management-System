
import sqlite3

def connect_db():
    return sqlite3.connect("students.db")

def add_student():
    conn = connect_db()
    cursor = conn.cursor()
    try:
        roll = int(input("Enter Roll Number: "))
        cursor.execute("SELECT * FROM student_details WHERE roll_number=?", (roll,))
        if cursor.fetchone():
            print("Roll number already exists.")
            return
        name = input("Enter Student Name: ")
        age = int(input("Enter Age: "))
        department = input("Enter Department: ")
        marks = float(input("Enter Marks: "))
        if age <= 0 or marks < 0 or marks > 100:
            print("Invalid age or marks. Marks must be between 0 and 100.")
        else:
            cursor.execute(
                "INSERT INTO student_details VALUES (?, ?, ?, ?, ?)",
                (roll, name, age, department, marks)
            )
            conn.commit()
            print("Student added successfully.")
    except ValueError:
        print("Please enter valid numeric values.")
    finally:
        conn.close()

def show_table(students):
    if not students:
        print("No student records found.")
        return
    print("\n" + "=" * 85)
    print(f"{'Roll No':<12}{'Name':<23}{'Age':<9}{'Department':<19}{'Marks':<10}")
    print("-" * 85)
    for student in students:
        print(f"{student[0]:<12}{student[1]:<23}{student[2]:<9}{student[3]:<19}{student[4]:<10}")
    print("=" * 85)
    print("Total Students:", len(students))

def display_students():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM student_details ORDER BY roll_number")
    students = cursor.fetchall()
    conn.close()
    show_table(students)

def search_student():
    conn = connect_db()
    cursor = conn.cursor()
    try:
        roll = int(input("Enter Roll Number to Search: "))
        cursor.execute("SELECT * FROM student_details WHERE roll_number=?", (roll,))
        student = cursor.fetchone()
        if student:
            print("\nStudent Found")
            print("Roll Number:", student[0])
            print("Name:", student[1])
            print("Age:", student[2])
            print("Department:", student[3])
            print("Marks:", student[4])
        else:
            print("Student not found.")
    except ValueError:
        print("Enter a valid roll number.")
    finally:
        conn.close()

def update_student():
    conn = connect_db()
    cursor = conn.cursor()
    try:
        roll = int(input("Enter Roll Number to Update: "))
        cursor.execute("SELECT * FROM student_details WHERE roll_number=?", (roll,))
        student = cursor.fetchone()
        if student:
            name = input("Enter New Name: ")
            age = int(input("Enter New Age: "))
            department = input("Enter New Department: ")
            marks = float(input("Enter New Marks: "))
            if age <= 0 or marks < 0 or marks > 100:
                print("Invalid age or marks. Marks must be between 0 and 100.")
            else:
                cursor.execute(
                    """UPDATE student_details
                    SET student_name=?, age=?, department=?, marks=?
                    WHERE roll_number=?""",
                    (name, age, department, marks, roll)
                )
                conn.commit()
                print("Student updated successfully.")
        else:
            print("Student not found.")
    except ValueError:
        print("Enter valid numeric values.")
    finally:
        conn.close()

def delete_student():
    conn = connect_db()
    cursor = conn.cursor()
    try:
        roll = int(input("Enter Roll Number to Delete: "))
        cursor.execute("SELECT * FROM student_details WHERE roll_number=?", (roll,))
        if cursor.fetchone():
            confirm = input("Are you sure you want to delete? (yes/no): ").lower()
            if confirm == "yes":
                cursor.execute("DELETE FROM student_details WHERE roll_number=?", (roll,))
                conn.commit()
                print("Student deleted successfully.")
            else:
                print("Deletion cancelled.")
        else:
            print("Student not found.")
    except ValueError:
        print("Enter a valid roll number.")
    finally:
        conn.close()

def sort_students():
    conn = connect_db()
    cursor = conn.cursor()
    try:
        print("\n========== SORT STUDENTS ==========")
        print("1. Sort by Roll Number")
        print("2. Sort by Name")
        print("3. Marks: Highest to Lowest")
        print("4. Marks: Lowest to Highest")
        choice = input("Enter Sorting Choice: ").strip()

        sort_options = {
            "1": "roll_number ASC",
            "2": "student_name COLLATE NOCASE ASC",
            "3": "marks DESC",
            "4": "marks ASC"
        }

        if choice not in sort_options:
            print("Invalid sorting choice.")
            return

        cursor.execute("SELECT * FROM student_details ORDER BY " + sort_options[choice])
        students = cursor.fetchall()
        show_table(students)
    finally:
        conn.close()

def student_statistics():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*), AVG(marks), MAX(marks), MIN(marks)
        FROM student_details
    """)
    result = cursor.fetchone()
    conn.close()

    print("\n========== STUDENT STATISTICS ==========")
    print("Total Students:", result[0])
    if result[0] > 0:
        print("Average Marks:", round(result[1], 2))
        print("Highest Marks:", result[2])
        print("Lowest Marks:", result[3])
    else:
        print("No student records available.")
    print("=" * 40)

def department_report():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT department, COUNT(*), ROUND(AVG(marks), 2), MAX(marks)
        FROM student_details
        GROUP BY department
        ORDER BY department
    """)

    departments = cursor.fetchall()
    conn.close()

    print("\n========== DEPARTMENT-WISE REPORT ==========")

    if not departments:
        print("No student records available.")
    else:
        print(f"{'Department':<20}{'Students':<12}{'Average':<12}{'Highest':<12}")
        print("-" * 56)

        for department in departments:
            print(f"{department[0]:<20}{department[1]:<12}{department[2]:<12}{department[3]:<12}")

    print("=" * 56)

def main():
    while True:
        print("\n========== STUDENT MANAGEMENT SYSTEM ==========")
        print("1. Add Student")
        print("2. Display All Students")
        print("3. Search Student")
        print("4. Update Student")
        print("5. Delete Student")
        print("6. Sort Students")
        print("7. Student Statistics")
        print("8. Exit")
        print("9. Department-wise Student Report")
        print("=" * 49)

        choice = input("Enter Your Choice: ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            display_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            update_student()
        elif choice == "5":
            delete_student()
        elif choice == "6":
            sort_students()
        elif choice == "7":
            student_statistics()
        elif choice == "8":
            print("Thank you for using Student Management System!")
            break
        elif choice == "9":
            department_report()
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
