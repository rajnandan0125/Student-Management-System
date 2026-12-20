
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
from datetime import datetime

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


BG = "#F3F6FC"
DARK = "#172554"
PRIMARY = "#2563EB"
WHITE = "#FFFFFF"
TEXT = "#334155"

DB_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "students.db"
)


def connect_db():
    return sqlite3.connect(DB_PATH)


def calculate_grade(marks):
    if marks >= 90:
        return "A+"
    elif marks >= 80:
        return "A"
    elif marks >= 70:
        return "B"
    elif marks >= 60:
        return "C"
    else:
        return "Fail"


class PerformanceAnalysis:

    def __init__(self, root):
        self.root = root
        self.root.title("Student Performance Analysis")
        self.root.geometry("1050x700")
        self.root.configure(bg=BG)

        self.build_interface()
        self.load_performance()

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
            text="STUDENT PERFORMANCE ANALYSIS",
            font=("Segoe UI", 19, "bold"),
            bg=DARK,
            fg=WHITE
        ).pack(pady=17)

        dashboard = tk.Frame(
            self.root,
            bg=BG
        )
        dashboard.pack(fill="x", padx=20, pady=15)

        self.total_card = self.create_card(
            dashboard,
            "Total Students",
            "0"
        )

        self.average_card = self.create_card(
            dashboard,
            "Average Marks",
            "0"
        )

        self.passed_card = self.create_card(
            dashboard,
            "Passed Students",
            "0"
        )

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
            text="STUDENT PERFORMANCE RECORDS",
            font=("Segoe UI", 14, "bold"),
            bg=WHITE,
            fg=DARK
        ).pack(pady=10)

        columns = (
            "roll",
            "name",
            "department",
            "marks",
            "grade"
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
            "marks": "Marks",
            "grade": "Grade"
        }

        for column, heading in headings.items():
            self.tree.heading(column, text=heading)
            self.tree.column(
                column,
                width=160,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(10, 0),
            pady=10
        )

        scrollbar.pack(
            side="right",
            fill="y",
            pady=10
        )

        buttons = tk.Frame(
            self.root,
            bg=BG
        )
        buttons.pack(pady=15)

        self.create_button(
            buttons,
            "Refresh Analysis",
            self.load_performance,
            PRIMARY
        ).pack(side="left", padx=6)

        self.create_button(
            buttons,
            "View Performance Charts",
            self.show_charts,
            "#7C3AED"
        ).pack(side="left", padx=6)

        self.create_button(
            buttons,
            "Generate Report Card",
            self.generate_report_card,
            "#059669"
        ).pack(side="left", padx=6)

    def create_card(self, parent, title, value):

        card = tk.Frame(
            parent,
            bg=WHITE,
            padx=20,
            pady=15
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=8
        )

        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 11),
            bg=WHITE,
            fg=TEXT
        ).pack(anchor="w")

        number = tk.Label(
            card,
            text=value,
            font=("Segoe UI", 23, "bold"),
            bg=WHITE,
            fg=PRIMARY
        )

        number.pack(anchor="w", pady=5)

        return number

    def create_button(self, parent, text, command, color):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=WHITE,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=15,
            pady=9,
            cursor="hand2"
        )

    def load_performance(self):

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT roll_number, student_name,
                       department, marks
                FROM student_details
                ORDER BY marks DESC
            """)

            records = cursor.fetchall()
            conn.close()

            for item in self.tree.get_children():
                self.tree.delete(item)

            total = len(records)

            if total > 0:
                average = sum(
                    record[3] for record in records
                ) / total

                passed = sum(
                    1 for record in records
                    if calculate_grade(record[3]) != "Fail"
                )
            else:
                average = 0
                passed = 0

            self.total_card.config(text=str(total))
            self.average_card.config(text=f"{average:.2f}")
            self.passed_card.config(text=str(passed))

            for record in records:

                grade = calculate_grade(record[3])

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        record[0],
                        record[1],
                        record[2],
                        record[3],
                        grade
                    )
                )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

    def generate_report_card(self):

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select Student",
                "Please select a student from the table first."
            )
            return

        values = self.tree.item(
            selected[0],
            "values"
        )

        roll_number = values[0]

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT roll_number, student_name,
                       age, department, marks
                FROM student_details
                WHERE roll_number = ?
            """, (roll_number,))

            student = cursor.fetchone()
            conn.close()

            if student is None:
                messagebox.showerror(
                    "Not Found",
                    "Student record was not found."
                )
                return

            roll, name, age, department, marks = student
            grade = calculate_grade(marks)

            result = "PASS" if grade != "Fail" else "FAIL"

            file_path = filedialog.asksaveasfilename(
                title="Save Student Report Card",
                defaultextension=".pdf",
                initialfile=f"Report_Card_{roll}.pdf",
                filetypes=[
                    ("PDF Files", "*.pdf")
                ]
            )

            if not file_path:
                return

            self.create_report_pdf(
                file_path,
                roll,
                name,
                age,
                department,
                marks,
                grade,
                result
            )

            messagebox.showinfo(
                "Success",
                f"Report card generated successfully!\n\nSaved at:\n{file_path}"
            )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "Report Error",
                str(error)
            )

    def create_report_pdf(
        self,
        file_path,
        roll,
        name,
        age,
        department,
        marks,
        grade,
        result
    ):

        document = SimpleDocTemplate(
            file_path,
            pagesize=A4,
            rightMargin=45,
            leftMargin=45,
            topMargin=55,
            bottomMargin=45
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            fontSize=22,
            textColor=colors.HexColor("#172554"),
            alignment=TA_CENTER,
            spaceAfter=10
        )

        subtitle_style = ParagraphStyle(
            "Subtitle",
            parent=styles["Normal"],
            fontSize=12,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#475569")
        )

        story = []

        story.append(
            Paragraph(
                "STUDENT PERFORMANCE REPORT CARD",
                title_style
            )
        )

        story.append(
            Paragraph(
                "Student Management System",
                subtitle_style
            )
        )

        story.append(Spacer(1, 35))

        student_data = [
            ["Student Information", "Details"],
            ["Roll Number", str(roll)],
            ["Student Name", str(name)],
            ["Age", str(age) if age is not None else "Not Provided"],
            ["Department", str(department)],
            ["Marks", f"{marks:.2f} / 100"],
            ["Grade", str(grade)],
            ["Result", str(result)]
        ]

        table = Table(
            student_data,
            colWidths=[190, 270],
            rowHeights=35
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#172554")),

            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.white),

            ("FONTNAME", (0, 0), (-1, 0),
             "Helvetica-Bold"),

            ("FONTNAME", (0, 1), (0, -1),
             "Helvetica-Bold"),

            ("BACKGROUND", (0, 1), (0, -1),
             colors.HexColor("#DBEAFE")),

            ("BACKGROUND", (1, 1), (1, -1),
             colors.HexColor("#F8FAFC")),

            ("TEXTCOLOR", (0, 1), (-1, -1),
             colors.HexColor("#334155")),

            ("GRID", (0, 0), (-1, -1), 0.7,
             colors.HexColor("#CBD5E1")),

            ("ALIGN", (0, 0), (-1, -1), "LEFT"),

            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            ("LEFTPADDING", (0, 0), (-1, -1), 12)
        ]))

        story.append(table)
        story.append(Spacer(1, 35))

        generated_date = datetime.now().strftime(
            "%d-%m-%Y %I:%M %p"
        )

        story.append(
            Paragraph(
                f"Report Generated On: {generated_date}",
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 50))

        story.append(
            Paragraph(
                "__________________________",
                ParagraphStyle(
                    "Signature",
                    parent=styles["Normal"],
                    alignment=TA_CENTER
                )
            )
        )

        story.append(
            Paragraph(
                "Authorized Signature",
                ParagraphStyle(
                    "SignatureText",
                    parent=styles["Normal"],
                    alignment=TA_CENTER
                )
            )
        )

        document.build(story)

    def show_charts(self):

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT student_name, department, marks
                FROM student_details
                ORDER BY marks DESC
            """)

            records = cursor.fetchall()
            conn.close()

            if not records:
                messagebox.showinfo(
                    "Performance Charts",
                    "No student records available to create charts."
                )
                return

            chart_window = tk.Toplevel(self.root)
            chart_window.title("Student Performance Charts")
            chart_window.geometry("1150x750")
            chart_window.configure(bg=BG)

            tk.Label(
                chart_window,
                text="STUDENT PERFORMANCE CHARTS",
                font=("Segoe UI", 18, "bold"),
                bg=DARK,
                fg=WHITE,
                pady=15
            ).pack(fill="x")

            figure = Figure(
                figsize=(12, 7),
                dpi=100
            )

            ax1 = figure.add_subplot(221)

            names = [record[0] for record in records]
            marks = [record[2] for record in records]

            ax1.bar(names, marks)
            ax1.set_title("Student-wise Marks")
            ax1.set_xlabel("Students")
            ax1.set_ylabel("Marks")
            ax1.tick_params(
                axis="x",
                rotation=45,
                labelsize=8
            )

            ax2 = figure.add_subplot(222)

            grade_counts = {
                "A+": 0,
                "A": 0,
                "B": 0,
                "C": 0,
                "Fail": 0
            }

            for record in records:
                grade = calculate_grade(record[2])
                grade_counts[grade] += 1

            labels = [
                grade for grade, count in grade_counts.items()
                if count > 0
            ]

            values = [
                count for count in grade_counts.values()
                if count > 0
            ]

            ax2.pie(
                values,
                labels=labels,
                autopct="%1.1f%%",
                startangle=90
            )

            ax2.set_title("Grade Distribution")

            ax3 = figure.add_subplot(212)

            department_data = {}

            for name, department, marks in records:

                if department not in department_data:
                    department_data[department] = []

                department_data[department].append(marks)

            departments = list(department_data.keys())

            averages = [
                sum(department_data[department])
                / len(department_data[department])
                for department in departments
            ]

            ax3.bar(departments, averages)
            ax3.set_title("Department-wise Average Marks")
            ax3.set_xlabel("Departments")
            ax3.set_ylabel("Average Marks")

            ax3.tick_params(
                axis="x",
                rotation=20
            )

            figure.tight_layout(pad=3)

            canvas = FigureCanvasTkAgg(
                figure,
                master=chart_window
            )

            canvas.draw()

            canvas.get_tk_widget().pack(
                fill="both",
                expand=True,
                padx=10,
                pady=10
            )

            self.create_button(
                chart_window,
                "Close Charts",
                chart_window.destroy,
                "#64748B"
            ).pack(pady=10)

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "Chart Error",
                str(error)
            )


if __name__ == "__main__":

    root = tk.Tk()

    app = PerformanceAnalysis(root)

    root.mainloop()
