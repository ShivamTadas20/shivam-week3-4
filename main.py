import os
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, messagebox

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class Student:
    """Simple class to store student information and compute marks."""

    def __init__(self, student_id, name, gender, math, science, english):
        try:
            self.student_id = int(student_id)
        except ValueError:
            self.student_id = student_id
        self.name = name
        self.gender = gender
        self.math = math
        self.science = science
        self.english = english

    def total_marks(self):
        return self.math + self.science + self.english

    def average_marks(self):
        return self.total_marks() / 3


def read_students(csv_file):
    """Read student data from a CSV file and create Student objects."""
    students = []

    with open(csv_file, "r", encoding="utf-8") as file:
        next(file)
        for line in file:
            values = [item.strip() for item in line.rstrip("\n").split(",")]
            if len(values) < 6:
                continue

            student_id, name, gender, math, science, english = values

            math_score = float(math) if math else np.nan
            science_score = float(science) if science else np.nan
            english_score = float(english) if english else np.nan

            students.append(
                Student(student_id, name, gender, math_score, science_score, english_score)
            )

    return students


def calculate_numpy_stats(values):
    """Use NumPy to calculate basic statistics."""
    arr = np.array(values, dtype=float)
    return {
        "mean": np.mean(arr),
        "maximum": np.max(arr),
        "minimum": np.min(arr),
        "std": np.std(arr),
    }


def build_dataframe(students):
    """Create a Pandas DataFrame with total and average columns."""
    data = [
        {
            "Student_ID": student.student_id,
            "Name": student.name,
            "Gender": student.gender,
            "Math": student.math,
            "Science": student.science,
            "English": student.english,
        }
        for student in students
    ]

    df = pd.DataFrame(data)
    df["Total"] = df[["Math", "Science", "English"]].sum(axis=1)
    df["Average"] = df["Total"] / 3
    df = df.fillna(0)
    df = df.sort_values(by="Average", ascending=False).reset_index(drop=True)
    return df


def get_dashboard_metrics(df):
    """Create summary statistics for the dashboard cards."""
    if df.empty:
        return {
            "students": 0,
            "female": 0,
            "male": 0,
            "top_student": "None",
            "top_average": "0.00",
        }

    top_row = df.iloc[0]
    return {
        "students": len(df),
        "female": int((df["Gender"] == "Female").sum()),
        "male": int((df["Gender"] == "Male").sum()),
        "top_student": top_row["Name"],
        "top_average": f"{top_row['Average']:.2f}",
    }


def plot_analysis(df):
    """Create a pie chart of subject average marks and save it to the plots folder."""
    output_dir = "plots"
    os.makedirs(output_dir, exist_ok=True)

    subject_averages = {
        "Math": df["Math"].mean(),
        "Science": df["Science"].mean(),
        "English": df["English"].mean(),
    }

    labels = list(subject_averages.keys())
    values = list(subject_averages.values())

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90, wedgeprops={"edgecolor": "white"})
    ax.set_title("Average Marks by Subject")
    ax.axis("equal")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "subject_average_pie_chart.png"), dpi=180)
    plt.close(fig)


class StudentAnalysisApp(tk.Tk):
    """Professional desktop dashboard for viewing student performance data."""

    def __init__(self, df):
        super().__init__()
        self.df = df.copy()
        self.filtered_df = df.copy()
        self.chart_canvas = None
        self.title("Student Performance Analysis")
        self.geometry("1200x760")
        self.minsize(1100, 720)
        self.configure(bg="#f2f5fa")

        self._build_ui()
        self.refresh_data()

    def _build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#f2f5fa")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", background="#f2f5fa", foreground="#1f2937", font=("Segoe UI", 22, "bold"))
        style.configure("Subtitle.TLabel", background="#f2f5fa", foreground="#4b5563", font=("Segoe UI", 10))
        style.configure("MetricTitle.TLabel", background="#ffffff", foreground="#6b7280", font=("Segoe UI", 10))
        style.configure("MetricValue.TLabel", background="#ffffff", foreground="#111827", font=("Segoe UI", 16, "bold"))
        style.configure("Header.TLabel", background="#ffffff", foreground="#374151", font=("Segoe UI", 10, "bold"))
        style.configure("TButton", font=("Segoe UI", 10))

        header_frame = ttk.Frame(self, padding=(24, 20, 24, 10))
        header_frame.pack(fill="x")

        ttk.Label(header_frame, text="Student Performance Analysis", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header_frame,
            text="A professional dashboard for reviewing academic performance, trends, and student rankings.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        metrics_frame = ttk.Frame(self, padding=(24, 8, 24, 8))
        metrics_frame.pack(fill="x")

        self.metric_vars = {
            "students": tk.StringVar(value="0"),
            "female": tk.StringVar(value="0"),
            "male": tk.StringVar(value="0"),
            "top_student": tk.StringVar(value="-"),
            "top_average": tk.StringVar(value="0.00"),
        }

        metric_cards = [
            ("Total Students", "students", "#2563eb"),
            ("Female Students", "female", "#db2777"),
            ("Male Students", "male", "#0891b2"),
            ("Top Student Avg", "top_average", "#16a34a"),
        ]

        for index, (label_text, var_key, color) in enumerate(metric_cards):
            card = ttk.Frame(metrics_frame, style="Card.TFrame", padding=(16, 14, 16, 14))
            card.grid(row=0, column=index, padx=(0, 12), sticky="nsew")
            ttk.Label(card, text=label_text, style="MetricTitle.TLabel", foreground=color).pack(anchor="w")
            ttk.Label(card, textvariable=self.metric_vars[var_key], style="MetricValue.TLabel", foreground=color).pack(anchor="w", pady=(6, 0))

        metrics_frame.columnconfigure((0, 1, 2, 3), weight=1)

        controls_frame = ttk.Frame(self, padding=(24, 8, 24, 8))
        controls_frame.pack(fill="x")

        ttk.Label(controls_frame, text="Filter by gender:").grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.gender_var = tk.StringVar(value="All")
        gender_combo = ttk.Combobox(
            controls_frame,
            textvariable=self.gender_var,
            values=["All", "Female", "Male"],
            state="readonly",
            width=16,
        )
        gender_combo.grid(row=0, column=1, sticky="w")

        ttk.Label(controls_frame, text="Sort by:").grid(row=0, column=2, sticky="w", padx=(16, 8))
        self.sort_var = tk.StringVar(value="Highest Average")
        sort_combo = ttk.Combobox(
            controls_frame,
            textvariable=self.sort_var,
            values=["Highest Average", "Lowest Average", "Student ID"],
            state="readonly",
            width=18,
        )
        sort_combo.grid(row=0, column=3, sticky="w")

        ttk.Label(controls_frame, text="Search name:").grid(row=0, column=4, sticky="w", padx=(16, 8))
        self.search_var = tk.StringVar(value="")
        search_entry = ttk.Entry(controls_frame, textvariable=self.search_var, width=24)
        search_entry.grid(row=0, column=5, sticky="w")

        refresh_btn = ttk.Button(controls_frame, text="Refresh", command=self.refresh_data)
        refresh_btn.grid(row=0, column=6, padx=(16, 8))

        edit_btn = ttk.Button(controls_frame, text="Edit Selected Student", command=self.edit_selected_student)
        edit_btn.grid(row=0, column=7, padx=(0, 8))

        charts_btn = ttk.Button(controls_frame, text="Show Pie Chart", command=self.show_pie_chart_window)
        charts_btn.grid(row=0, column=8)

        controls_frame.columnconfigure((0, 1, 2, 3, 4, 5, 6, 7, 8), weight=0)

        table_frame = ttk.Frame(self, padding=(24, 0, 24, 12))
        table_frame.pack(fill="both", expand=True)

        columns = ["Student_ID", "Name", "Gender", "Math", "Science", "English", "Total", "Average"]
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=16)
        self.tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=110, anchor="center")

        self.tree.column("Name", width=180, anchor="w")
        self.tree.column("Student_ID", width=90)
        self.tree.column("Average", width=100)

    def refresh_data(self):
        filtered = self.df.copy()

        gender_filter = self.gender_var.get()
        if gender_filter != "All":
            filtered = filtered[filtered["Gender"] == gender_filter]

        search_term = self.search_var.get().strip().lower()
        if search_term:
            filtered = filtered[filtered["Name"].str.lower().str.contains(search_term, na=False)]

        sort_option = self.sort_var.get()
        if sort_option == "Highest Average":
            filtered = filtered.sort_values("Average", ascending=False)
        elif sort_option == "Lowest Average":
            filtered = filtered.sort_values("Average", ascending=True)
        else:
            filtered = filtered.sort_values("Student_ID", ascending=True)

        self.filtered_df = filtered.reset_index(drop=True)
        self._populate_tree()
        self._update_metrics()

    def _populate_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        display_df = self.filtered_df.copy()
        display_df["Average"] = display_df["Average"].round(2)
        display_df["Total"] = display_df["Total"].round(2)

        for _, row in display_df.iterrows():
            self.tree.insert(
                "",
                "end",
                values=[
                    row["Student_ID"],
                    row["Name"],
                    row["Gender"],
                    f"{row['Math']:.2f}",
                    f"{row['Science']:.2f}",
                    f"{row['English']:.2f}",
                    f"{row['Total']:.2f}",
                    f"{row['Average']:.2f}",
                ],
            )

    def _update_metrics(self):
        metrics = get_dashboard_metrics(self.filtered_df)
        self.metric_vars["students"].set(str(metrics["students"]))
        self.metric_vars["female"].set(str(metrics["female"]))
        self.metric_vars["male"].set(str(metrics["male"]))
        self.metric_vars["top_student"].set(metrics["top_student"])
        self.metric_vars["top_average"].set(metrics["top_average"])

    def show_pie_chart_window(self):
        chart_window = tk.Toplevel(self)
        chart_window.title("Subject Average Pie Chart")
        chart_window.geometry("680x520")
        chart_window.transient(self)

        fig = Figure(figsize=(6.2, 5.5), dpi=110)
        ax = fig.add_subplot(111)

        subject_averages = {
            "Math": self.filtered_df["Math"].mean(),
            "Science": self.filtered_df["Science"].mean(),
            "English": self.filtered_df["English"].mean(),
        }

        labels = list(subject_averages.keys())
        values = list(subject_averages.values())
        ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90, wedgeprops={"edgecolor": "white"})
        ax.set_title("Average Marks by Subject")
        ax.axis("equal")

        canvas = FigureCanvasTkAgg(fig, master=chart_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=12)

    def edit_selected_student(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showinfo("No selection", "Select a student from the table first.")
            return

        student_id = self.tree.item(selected_items[0], "values")[0]
        student_row = self.df[self.df["Student_ID"] == int(student_id)]

        if student_row.empty:
            messagebox.showerror("Student not found", "The selected student could not be found.")
            return

        student_row = student_row.iloc[0]

        edit_window = tk.Toplevel(self)
        edit_window.title("Edit Student Marks")
        edit_window.geometry("320x220")
        edit_window.transient(self)
        edit_window.grab_set()

        tk.Label(edit_window, text=f"Editing {student_row['Name']}", font=("Segoe UI", 12, "bold")).pack(pady=(12, 8))

        fields = {}
        for label, key in [("Math", "Math"), ("Science", "Science"), ("English", "English")]:
            frame = tk.Frame(edit_window)
            frame.pack(fill="x", padx=16, pady=4)
            tk.Label(frame, text=label, width=10).pack(side="left")
            var = tk.StringVar(value=str(student_row[key]))
            fields[key] = var
            tk.Entry(frame, textvariable=var, width=12).pack(side="left")

        def save_changes():
            try:
                self.df.loc[self.df["Student_ID"] == int(student_id), "Math"] = float(fields["Math"].get())
                self.df.loc[self.df["Student_ID"] == int(student_id), "Science"] = float(fields["Science"].get())
                self.df.loc[self.df["Student_ID"] == int(student_id), "English"] = float(fields["English"].get())
            except ValueError:
                messagebox.showerror("Invalid input", "Please enter numeric marks.")
                return

            self.df["Total"] = self.df[["Math", "Science", "English"]].sum(axis=1)
            self.df["Average"] = self.df["Total"] / 3
            self.df = self.df.fillna(0)
            self.refresh_data()
            edit_window.destroy()

        buttons_frame = tk.Frame(edit_window)
        buttons_frame.pack(pady=(10, 8))
        ttk.Button(buttons_frame, text="Save", command=save_changes).pack(side="left", padx=6)
        ttk.Button(buttons_frame, text="Cancel", command=edit_window.destroy).pack(side="left")

    def open_plot_folder(self):
        plot_dir = os.path.join(os.getcwd(), "plots")
        if os.path.isdir(plot_dir):
            try:
                if sys.platform.startswith("win"):
                    os.startfile(plot_dir)
                else:
                    subprocess.Popen(["xdg-open", plot_dir])
            except Exception as exc:
                messagebox.showerror("Unable to open folder", str(exc))
        else:
            messagebox.showinfo("No plots found", "Plots will appear after you run the application.")


def main():
    csv_file = "students.csv"
    students = read_students(csv_file)
    df = build_dataframe(students)

    math_scores = np.array([student.math for student in students], dtype=float)
    print("NumPy statistics for Math marks:")
    math_stats = calculate_numpy_stats(math_scores)
    for key, value in math_stats.items():
        print(f"{key}: {value:.2f}")

    plot_analysis(df)
    app = StudentAnalysisApp(df)
    app.mainloop()


if __name__ == "__main__":
    main()
