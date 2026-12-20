
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
from datetime import datetime, date

BG = "#F3F6FC"
DARK = "#172554"
PRIMARY = "#2563EB"
WHITE = "#FFFFFF"

DB_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "students.db"
)


def connect_db():
    return sqlite3.connect(DB_PATH)


def create_attendance_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_number INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL,
            UNIQUE(roll_number, attendance_date)
        )
    """)

    conn.commit()
    conn.close()


class AttendanceManager:

    def __init__(self, root):
        self.root = root
        self.root.title("Student Attendance Management")
        self.root.geometry("950x650")
        self.root.configure(bg=BG)

        create_attendance_table()
        self.build_interface()
        self.load_students()

    def build_interface(self):

        header = tk.Frame(
            self.root,
            bg=DARK,
            height=70
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="STUDENT ATTENDANCE MANAGEMENT",
            font=("Segoe UI", 18, "bold"),
            bg=DARK,
            fg=WHITE
        ).pack(pady=18)

        controls = tk.Frame(self.root, bg=BG)
        controls.pack(fill="x", padx=20, pady=15)

        tk.Label(
            controls,
            text="Attendance Date:",
            font=("Segoe UI", 11, "bold"),
            bg=BG,
            fg=DARK
        ).pack(side="left", padx=5)

        self.date_entry = tk.Entry(
            controls,
            font=("Segoe UI", 11),
            width=15
        )
        self.date_entry.pack(side="left", padx=5)
        self.date_entry.insert(
            0,
            date.today().strftime("%Y-%m-%d")
        )

        self.create_button(
            controls,
            "Load Date",
            self.load_students,
            PRIMARY
        ).pack(side="left", padx=5)

        table_frame = tk.Frame(
            self.root,
            bg=WHITE
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        tk.Label(
            table_frame,
            text="STUDENT ATTENDANCE RECORDS",
            font=("Segoe UI", 14, "bold"),
            bg=WHITE,
            fg=DARK
        ).pack(pady=10)

        columns = (
            "roll",
            "name",
            "department",
            "status"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "roll": "Roll Number",
            "name": "Student Name",
            "department": "Department",
            "status": "Attendance Status"
        }

        for column, heading in headings.items():
            self.tree.heading(column, text=heading)
            self.tree.column(
                column,
                width=190,
                anchor="center"
            )

        self.tree.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        buttons = tk.Frame(self.root, bg=BG)
        buttons.pack(pady=15)

        self.create_button(
            buttons,
            "Mark Present",
            lambda: self.mark_status("Present"),
            "#15803D"
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Mark Absent",
            lambda: self.mark_status("Absent"),
            "#DC2626"
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Save Attendance",
            self.save_attendance,
            PRIMARY
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Attendance Report",
            self.show_report,
            "#7C3AED"
        ).pack(side="left", padx=5)

    def create_button(self, parent, text, command, color):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=WHITE,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=13,
            pady=9,
            cursor="hand2"
        )

    def get_selected_date(self):

        selected_date = self.date_entry.get().strip()

        try:
            datetime.strptime(selected_date, "%Y-%m-%d")
            return selected_date

        except ValueError:
            messagebox.showerror(
                "Invalid Date",
                "Enter the date in YYYY-MM-DD format."
            )
            return None

    def load_students(self):

        selected_date = self.get_selected_date()

        if not selected_date:
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    s.roll_number,
                    s.student_name,
                    s.department,
                    COALESCE(a.status, 'Not Marked')
                FROM student_details s
                LEFT JOIN attendance a
                    ON s.roll_number = a.roll_number
                    AND a.attendance_date = ?
                ORDER BY s.roll_number
            """, (selected_date,))

            records = cursor.fetchall()
            conn.close()

            for item in self.tree.get_children():
                self.tree.delete(item)

            for record in records:
                self.tree.insert(
                    "",
                    "end",
                    values=record
                )

            if not records:
                messagebox.showinfo(
                    "Attendance",
                    "No student records found."
                )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

    def mark_status(self, status):

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select Student",
                "Please select a student first."
            )
            return

        for item in selected:
            values = list(
                self.tree.item(item, "values")
            )

            values[3] = status

            self.tree.item(
                item,
                values=values
            )

    def save_attendance(self):

        selected_date = self.get_selected_date()

        if not selected_date:
            return

        records = [
            self.tree.item(item, "values")
            for item in self.tree.get_children()
        ]

        if not records:
            messagebox.showwarning(
                "No Students",
                "There are no student records to save."
            )
            return

        unmarked = [
            record[1]
            for record in records
            if record[3] == "Not Marked"
        ]

        if unmarked:
            messagebox.showwarning(
                "Incomplete Attendance",
                "Please mark every student Present or Absent."
            )
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()

            for record in records:
                cursor.execute("""
                    INSERT INTO attendance
                    (roll_number, attendance_date, status)
                    VALUES (?, ?, ?)
                    ON CONFLICT(roll_number, attendance_date)
                    DO UPDATE SET status = excluded.status
                """, (
                    record[0],
                    selected_date,
                    record[3]
                ))

            conn.commit()
            conn.close()

            messagebox.showinfo(
                "Success",
                "Attendance saved successfully!"
            )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

    def show_report(self):

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    s.roll_number,
                    s.student_name,
                    COUNT(a.id),
                    SUM(
                        CASE WHEN a.status = 'Present'
                        THEN 1 ELSE 0 END
                    )
                FROM student_details s
                LEFT JOIN attendance a
                    ON s.roll_number = a.roll_number
                GROUP BY s.roll_number, s.student_name
                ORDER BY s.roll_number
            """)

            records = cursor.fetchall()
            conn.close()

            if not records:
                messagebox.showinfo(
                    "Attendance Report",
                    "No student records available."
                )
                return

            report_window = tk.Toplevel(self.root)
            report_window.title("Attendance Report")
            report_window.geometry("750x450")
            report_window.configure(bg=BG)

            tk.Label(
                report_window,
                text="STUDENT ATTENDANCE REPORT",
                font=("Segoe UI", 17, "bold"),
                bg=DARK,
                fg=WHITE,
                pady=15
            ).pack(fill="x")

            columns = (
                "roll",
                "name",
                "total",
                "present",
                "percentage"
            )

            report_tree = ttk.Treeview(
                report_window,
                columns=columns,
                show="headings"
            )

            headings = {
                "roll": "Roll Number",
                "name": "Student Name",
                "total": "Total Days",
                "present": "Present Days",
                "percentage": "Attendance %"
            }

            for column, heading in headings.items():
                report_tree.heading(column, text=heading)
                report_tree.column(
                    column,
                    width=135,
                    anchor="center"
                )

            for roll, name, total, present in records:

                total = total or 0
                present = present or 0

                percentage = (
                    (present / total) * 100
                    if total > 0 else 0
                )

                report_tree.insert(
                    "",
                    "end",
                    values=(
                        roll,
                        name,
                        total,
                        present,
                        f"{percentage:.2f}%"
                    )
                )

            report_tree.pack(
                fill="both",
                expand=True,
                padx=15,
                pady=15
            )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )


if __name__ == "__main__":

    root = tk.Tk()
    app = AttendanceManager(root)
    root.mainloop()
