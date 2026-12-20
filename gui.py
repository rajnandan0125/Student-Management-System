
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import subprocess
import sys
import os
from datetime import datetime

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "students.db")

BG = "#F3F6FC"
PRIMARY = "#2563EB"
DARK = "#172554"
WHITE = "#FFFFFF"
TEXT = "#334155"


def connect_db():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_details (
            roll_number INTEGER PRIMARY KEY,
            student_name TEXT NOT NULL,
            age INTEGER,
            department TEXT,
            marks REAL
        )
    """)
    conn.commit()
    conn.close()


class StudentManagementSystem:

    def __init__(self, root):
        self.root = root
        self.root.title("Student Management System")
        self.root.geometry("1150x750")
        self.root.configure(bg=BG)
        self.root.minsize(950, 650)

        initialize_database()

        self.roll_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.age_var = tk.StringVar()
        self.dept_var = tk.StringVar()
        self.marks_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.sort_var = tk.StringVar(value="Roll Number")

        self.build_header()
        self.build_dashboard()
        self.build_form()
        self.build_table()

        self.refresh_all()

    def build_header(self):
        header = tk.Frame(self.root, bg=DARK, height=75)
        header.pack(fill="x")

        tk.Label(
            header,
            text="STUDENT MANAGEMENT SYSTEM",
            font=("Arial", 22, "bold"),
            bg=DARK,
            fg=WHITE
        ).pack(pady=20)

    def create_button(self, parent, text, command, color=PRIMARY):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=WHITE,
            activebackground=color,
            activeforeground=WHITE,
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=12,
            pady=8,
            cursor="hand2"
        )

    def build_dashboard(self):
        frame = tk.Frame(self.root, bg=BG)
        frame.pack(fill="x", padx=15, pady=10)

        self.total_label = self.create_card(
            frame, "Total Students", "0", "#2563EB"
        )
        self.average_label = self.create_card(
            frame, "Average Marks", "0", "#0F766E"
        )
        self.highest_label = self.create_card(
            frame, "Highest Marks", "0", "#7C3AED"
        )

    def create_card(self, parent, title, value, color):
        card = tk.Frame(parent, bg=color, padx=25, pady=12)
        card.pack(side="left", expand=True, fill="x", padx=8)

        tk.Label(
            card, text=title, bg=color, fg=WHITE,
            font=("Arial", 11, "bold")
        ).pack()

        label = tk.Label(
            card, text=value, bg=color, fg=WHITE,
            font=("Arial", 20, "bold")
        )
        label.pack(pady=5)
        return label

    def build_form(self):
        frame = tk.LabelFrame(
            self.root,
            text="Student Details",
            bg=WHITE,
            fg=DARK,
            font=("Arial", 12, "bold"),
            padx=10,
            pady=10
        )
        frame.pack(fill="x", padx=20, pady=8)

        fields = [
            ("Roll Number", self.roll_var),
            ("Name", self.name_var),
            ("Age", self.age_var),
            ("Department", self.dept_var),
            ("Marks", self.marks_var)
        ]

        for index, (label, variable) in enumerate(fields):
            tk.Label(
                frame, text=label, bg=WHITE, fg=TEXT,
                font=("Arial", 10, "bold")
            ).grid(row=0, column=index, padx=8, pady=5)

            tk.Entry(
                frame, textvariable=variable, width=18,
                font=("Arial", 10)
            ).grid(row=1, column=index, padx=8, pady=5)

        buttons = tk.Frame(frame, bg=WHITE)
        buttons.grid(row=2, column=0, columnspan=5, pady=10)

        self.create_button(
            buttons, "Add Student", self.add_student, "#16A34A"
        ).pack(side="left", padx=5)

        self.create_button(
            buttons, "Update", self.update_student, "#2563EB"
        ).pack(side="left", padx=5)

        self.create_button(
            buttons, "Delete", self.delete_student, "#DC2626"
        ).pack(side="left", padx=5)

        self.create_button(
            buttons, "Clear Fields", self.clear_fields, "#64748B"
        ).pack(side="left", padx=5)

    def build_table(self):
        # Search row
        search_frame = tk.Frame(self.root, bg=BG)
        search_frame.pack(fill="x", padx=20, pady=5)

        tk.Label(
            search_frame, text="Search:",
            bg=BG, font=("Arial", 10, "bold")
        ).pack(side="left", padx=5)

        tk.Entry(
            search_frame, textvariable=self.search_var,
            width=35, font=("Arial", 10)
        ).pack(side="left", padx=5)

        self.create_button(
            search_frame, "Search", self.search_students
        ).pack(side="left", padx=5)

        self.create_button(
            search_frame, "Show All", self.refresh_table, "#64748B"
        ).pack(side="left", padx=5)

        # Sorting row
        sort_frame = tk.Frame(self.root, bg=BG)
        sort_frame.pack(fill="x", padx=20, pady=5)

        tk.Label(
            sort_frame, text="Sort By:",
            bg=BG, font=("Arial", 10, "bold")
        ).pack(side="left", padx=5)

        ttk.Combobox(
            sort_frame,
            textvariable=self.sort_var,
            values=[
                "Roll Number",
                "Student Name",
                "Marks High to Low",
                "Marks Low to High"
            ],
            state="readonly",
            width=22
        ).pack(side="left", padx=5)

        self.create_button(
            sort_frame, "Apply Sorting", self.apply_sorting
        ).pack(side="left", padx=5)

        # Feature buttons in their own row
        feature_frame = tk.Frame(self.root, bg=BG)
        feature_frame.pack(fill="x", padx=20, pady=6)

        self.create_button(
            feature_frame, "Department Report",
            self.department_report, "#0F766E"
        ).pack(side="left", padx=5)

        self.create_button(
            feature_frame, "Performance Analysis",
            self.open_performance, "#7C3AED"
        ).pack(side="left", padx=5)

        self.create_button(
            feature_frame, "Attendance Management",
            self.open_attendance, "#D97706"
        ).pack(side="left", padx=5)

        # Export buttons in another row
        export_frame = tk.Frame(self.root, bg=BG)
        export_frame.pack(fill="x", padx=20, pady=5)

        self.create_button(
            export_frame, "Export Excel",
            self.export_excel, "#15803D"
        ).pack(side="left", padx=5)

        self.create_button(
            export_frame, "Export PDF",
            self.export_pdf, "#B91C1C"
        ).pack(side="left", padx=5)

        self.create_button(
            export_frame, "Import Excel",
            self.import_excel, "#475569"
        ).pack(side="left", padx=5)

        # Student table
        table_frame = tk.Frame(self.root, bg=WHITE)
        table_frame.pack(
            fill="both", expand=True, padx=20, pady=10
        )

        columns = (
            "roll_number",
            "student_name",
            "age",
            "department",
            "marks"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12
        )

        headings = {
            "roll_number": "Roll No",
            "student_name": "Name",
            "age": "Age",
            "department": "Department",
            "marks": "Marks"
        }

        for column, heading in headings.items():
            self.tree.heading(column, text=heading)
            self.tree.column(column, anchor="center", width=150)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(
            side="left", fill="both", expand=True
        )
        scrollbar.pack(side="right", fill="y")

        self.tree.bind(
            "<<TreeviewSelect>>", self.select_student
        )

    def get_students(self):
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT roll_number, student_name, age, department, marks
            FROM student_details
        """)
        rows = cursor.fetchall()
        conn.close()
        return rows

    def refresh_all(self):
        self.refresh_table()
        self.refresh_dashboard()

    def refresh_dashboard(self):
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*), AVG(marks), MAX(marks)
            FROM student_details
        """)

        total, average, highest = cursor.fetchone()
        conn.close()

        self.total_label.config(text=str(total or 0))
        self.average_label.config(
            text=f"{average:.2f}" if average is not None else "0"
        )
        self.highest_label.config(
            text=f"{highest:.2f}" if highest is not None else "0"
        )

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in self.get_students():
            self.tree.insert("", "end", values=row)

        self.refresh_dashboard()

    def validate_fields(self):
        try:
            roll = int(self.roll_var.get())
            name = self.name_var.get().strip()
            age = int(self.age_var.get())
            department = self.dept_var.get().strip()
            marks = float(self.marks_var.get())

            if not name or not department:
                raise ValueError("Name and Department are required.")

            if roll <= 0 or age <= 0:
                raise ValueError("Roll number and age must be positive.")

            if marks < 0 or marks > 100:
                raise ValueError("Marks must be between 0 and 100.")

            return roll, name, age, department, marks

        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))
            return None

    def add_student(self):
        data = self.validate_fields()
        if not data:
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO student_details
                (roll_number, student_name, age, department, marks)
                VALUES (?, ?, ?, ?, ?)
            """, data)

            conn.commit()
            conn.close()

            messagebox.showinfo(
                "Success", "Student added successfully."
            )
            self.clear_fields()
            self.refresh_all()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error", "Roll number already exists."
            )

    def update_student(self):
        data = self.validate_fields()
        if not data:
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE student_details
                SET student_name=?, age=?, department=?, marks=?
                WHERE roll_number=?
            """, (data[1], data[2], data[3], data[4], data[0]))

            updated = cursor.rowcount
            conn.commit()
            conn.close()

            if updated == 0:
                messagebox.showwarning(
                    "Not Found", "Student not found."
                )
            else:
                messagebox.showinfo(
                    "Success", "Student updated successfully."
                )

            self.clear_fields()
            self.refresh_all()

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def delete_student(self):
        if not self.roll_var.get().strip():
            messagebox.showwarning(
                "Select Student", "Enter or select a roll number."
            )
            return

        try:
            roll = int(self.roll_var.get())
        except ValueError:
            messagebox.showerror(
                "Invalid Input", "Enter a valid roll number."
            )
            return

        if not messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this student?"
        ):
            return

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM student_details WHERE roll_number=?",
            (roll,)
        )

        deleted = cursor.rowcount
        conn.commit()
        conn.close()

        if deleted:
            messagebox.showinfo(
                "Success", "Student deleted successfully."
            )
        else:
            messagebox.showwarning(
                "Not Found", "Student not found."
            )

        self.clear_fields()
        self.refresh_all()

    def clear_fields(self):
        self.roll_var.set("")
        self.name_var.set("")
        self.age_var.set("")
        self.dept_var.set("")
        self.marks_var.set("")

    def select_student(self, event=None):
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0], "values")

        self.roll_var.set(values[0])
        self.name_var.set(values[1])
        self.age_var.set(values[2])
        self.dept_var.set(values[3])
        self.marks_var.set(values[4])

    def search_students(self):
        keyword = self.search_var.get().strip()

        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT roll_number, student_name, age, department, marks
            FROM student_details
            WHERE CAST(roll_number AS TEXT) LIKE ?
               OR student_name LIKE ?
               OR department LIKE ?
            ORDER BY roll_number
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))

        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)

    def apply_sorting(self):
        sort_options = {
            "Roll Number": "roll_number ASC",
            "Student Name": "student_name ASC",
            "Marks High to Low": "marks DESC",
            "Marks Low to High": "marks ASC"
        }

        order = sort_options.get(
            self.sort_var.get(), "roll_number ASC"
        )

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(f"""
            SELECT roll_number, student_name, age, department, marks
            FROM student_details
            ORDER BY {order}
        """)

        rows = cursor.fetchall()
        conn.close()

        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in rows:
            self.tree.insert("", "end", values=row)

    def department_report(self):
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT department, COUNT(*), AVG(marks), MAX(marks)
            FROM student_details
            GROUP BY department
            ORDER BY department
        """)

        rows = cursor.fetchall()
        conn.close()

        if not rows:
            messagebox.showinfo(
                "Department Report", "No student records found."
            )
            return

        report = tk.Toplevel(self.root)
        report.title("Department-wise Report")
        report.geometry("650x350")
        report.configure(bg=WHITE)

        tk.Label(
            report, text="DEPARTMENT-WISE REPORT",
            font=("Arial", 16, "bold"),
            bg=WHITE, fg=DARK
        ).pack(pady=15)

        columns = ("Department", "Students", "Average", "Highest")
        table = ttk.Treeview(
            report, columns=columns, show="headings"
        )

        for col in columns:
            table.heading(col, text=col)
            table.column(col, anchor="center", width=140)

        table.pack(fill="both", expand=True, padx=15, pady=10)

        for row in rows:
            table.insert(
                "", "end",
                values=(
                    row[0],
                    row[1],
                    f"{row[2]:.2f}",
                    f"{row[3]:.2f}"
                )
            )

    def export_excel(self):
        rows = self.get_students()

        if not rows:
            messagebox.showinfo(
                "No Data", "No students to export."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel Files", "*.xlsx")]
        )

        if not path:
            return

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Students"

        headers = [
            "Roll Number", "Name", "Age", "Department", "Marks"
        ]
        sheet.append(headers)

        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                "solid", fgColor="1E3A8A"
            )
            cell.alignment = Alignment(horizontal="center")

        for row in rows:
            sheet.append(list(row))

        for column in sheet.columns:
            sheet.column_dimensions[
                column[0].column_letter
            ].width = 20

        try:
            workbook.save(path)
            messagebox.showinfo(
                "Success", "Excel file exported successfully."
            )
        except PermissionError:
            messagebox.showerror(
                "Permission Error",
                "Close the Excel file if it is already open."
            )

    def import_excel(self):
        path = filedialog.askopenfilename(
            filetypes=[("Excel Files", "*.xlsx")]
        )

        if not path:
            return

        try:
            workbook = load_workbook(path, data_only=True)
            sheet = workbook.active

            expected = [
                "Roll Number", "Name", "Age", "Department", "Marks"
            ]

            headers = [
                str(cell).strip() if cell is not None else ""
                for cell in next(sheet.iter_rows(
                    min_row=1, max_row=1, values_only=True
                ))
            ]

            if headers != expected:
                messagebox.showerror(
                    "Invalid File",
                    "Excel headers must be: " + ", ".join(expected)
                )
                return

            conn = connect_db()
            cursor = conn.cursor()

            imported = 0
            skipped = 0

            for row in sheet.iter_rows(
                min_row=2, values_only=True
            ):
                if not row or all(value is None for value in row):
                    continue

                try:
                    roll = int(row[0])
                    name = str(row[1]).strip()
                    age = int(row[2])
                    department = str(row[3]).strip()
                    marks = float(row[4])

                    if (
                        roll <= 0 or age <= 0
                        or not name or not department
                        or marks < 0 or marks > 100
                    ):
                        skipped += 1
                        continue

                    cursor.execute("""
                        INSERT OR IGNORE INTO student_details
                        (roll_number, student_name, age, department, marks)
                        VALUES (?, ?, ?, ?, ?)
                    """, (roll, name, age, department, marks))

                    if cursor.rowcount:
                        imported += 1
                    else:
                        skipped += 1

                except (ValueError, TypeError, IndexError):
                    skipped += 1

            conn.commit()
            conn.close()

            self.refresh_all()

            messagebox.showinfo(
                "Import Complete",
                f"Imported: {imported}\nSkipped: {skipped}"
            )

        except Exception as error:
            messagebox.showerror(
                "Import Error", str(error)
            )

    def export_pdf(self):
        rows = self.get_students()

        if not rows:
            messagebox.showinfo(
                "No Data", "No students to export."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")]
        )

        if not path:
            return

        try:
            document = SimpleDocTemplate(
                path,
                pagesize=landscape(A4)
            )

            styles = getSampleStyleSheet()
            elements = []

            elements.append(Paragraph(
                "STUDENT MANAGEMENT SYSTEM",
                styles["Title"]
            ))

            elements.append(Paragraph(
                "Student Details Report",
                styles["Heading2"]
            ))

            elements.append(Paragraph(
                "Generated on: " + datetime.now().strftime(
                    "%d-%m-%Y %H:%M"
                ),
                styles["Normal"]
            ))

            elements.append(Spacer(1, 15))

            data = [[
                "Roll Number", "Name", "Age",
                "Department", "Marks"
            ]]

            for row in rows:
                data.append(list(row))

            table = Table(data, repeatRows=1)

            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#172554")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#EFF6FF")]),
                ("PADDING", (0, 0), (-1, -1), 8)
            ]))

            elements.append(table)
            elements.append(Spacer(1, 15))
            elements.append(Paragraph(
                f"Total Students: {len(rows)}",
                styles["Normal"]
            ))

            document.build(elements)

            messagebox.showinfo(
                "Success", "PDF exported successfully."
            )

        except PermissionError:
            messagebox.showerror(
                "Permission Error",
                "Close the PDF if it is already open."
            )
        except Exception as error:
            messagebox.showerror("PDF Error", str(error))

    def open_performance(self):
        performance_path = os.path.join(
            BASE_DIR, "performance.py"
        )

        if not os.path.exists(performance_path):
            messagebox.showerror(
                "File Not Found",
                "performance.py was not found in the project folder."
            )
            return

        try:
            subprocess.Popen([
                sys.executable, performance_path
            ])
        except Exception as error:
            messagebox.showerror(
                "Error", str(error)
            )

    def open_attendance(self):
        attendance_path = os.path.join(
            BASE_DIR, "attendance.py"
        )

        if not os.path.exists(attendance_path):
            messagebox.showerror(
                "File Not Found",
                "attendance.py was not found in the project folder."
            )
            return

        try:
            subprocess.Popen([
                sys.executable, attendance_path
            ])
        except Exception as error:
            messagebox.showerror(
                "Error", str(error)
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = StudentManagementSystem(root)
    root.mainloop()
