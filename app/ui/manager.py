import tkinter as tk
import csv
from tkinter import messagebox, ttk
from datetime import datetime, date
from tkinter import filedialog

from db import (
    manager_employees,
    employee_team_rows,
    manager_activity,
    get_all_courses,
    assign_course
)


BACKGROUND_COLOUR = "#FFFFFF"
SIDEBAR_COLOUR = "#FFFFFF"
PRIMARY_PURPLE = "#7A3FF2"
DARK_PURPLE = "#4D2397"
LIGHT_PURPLE = "#F3EAFD"
TEXT_COLOUR = "#1F1630"
SECONDARY_TEXT_COLOUR = "#6B6474"
BORDER_COLOUR = "#DDD5E7"


def logout(root):

    confirmed = messagebox.askyesno(
        "Logout",
        "Are you sure you want to log out?",
        parent=root
    )

    if not confirmed:

        return

    from ui.login import open_login_page

    root.destroy()

    open_login_page()


def create_sidebar_button(
    parent,
    text,
    command,
    selected=False
):

    if selected:

        background = PRIMARY_PURPLE

        foreground = "#FFFFFF"

    else:

        background = SIDEBAR_COLOUR

        foreground = TEXT_COLOUR

    button = tk.Button(
        parent,
        text=text,
        command=command,
        font=(
            "Arial",
            10,
            "bold" if selected else "normal"
        ),
        foreground=foreground,
        background=background,
        activeforeground="#FFFFFF",
        activebackground=PRIMARY_PURPLE,
        relief="flat",
        borderwidth=0,
        anchor="w",
        padx=18,
        pady=9
    )

    button.pack(
        fill="x",
        padx=12,
        pady=3
    )


def create_manager_sidebar(
    root,
    user,
    selected_page
):

    sidebar = tk.Frame(
        root,
        width=190,
        background=SIDEBAR_COLOUR,
        highlightbackground=BORDER_COLOUR,
        highlightthickness=1
    )

    sidebar.pack(
        side="left",
        fill="y"
    )

    sidebar.pack_propagate(False)

    role_label = tk.Label(
        sidebar,
        text="MANAGER",
        font=("Arial", 11, "bold"),
        foreground=DARK_PURPLE,
        background=SIDEBAR_COLOUR
    )

    role_label.pack(
        anchor="w",
        padx=22,
        pady=(25, 15)
    )

    create_sidebar_button(
        sidebar,
        "Dashboard",
        lambda: change_page(
            root,
            open_manager_page,
            user
        ),
        selected=selected_page == "Dashboard"
    )

    create_sidebar_button(
        sidebar,
        "◦ Employees",
        lambda: change_page(
            root,
            open_employees_page,
            user
        ),
        selected=selected_page == "Employees"
    )

    create_sidebar_button(
        sidebar,
        "◦ Assign Course",
        lambda: change_page(
            root,
            open_assign_course_page,
            user
        ),
        selected=selected_page == "Assign Course"
    )

    create_sidebar_button(
        sidebar,
        "◦ Reports",
        lambda: change_page(
            root,
            open_reports_page,
            user
        ),
        selected=selected_page == "Reports"
    )

    create_sidebar_button(
        sidebar,
        "◦ Team Progress",
        lambda: change_page(
            root,
            open_team_progress_page,
            user
        ),
        selected=selected_page == "Team Progress"
    )

    logout_button = tk.Button(
        sidebar,
        text="↪ Logout",
        command=lambda: logout(root),
        font=("Arial", 10),
        foreground=TEXT_COLOUR,
        background=SIDEBAR_COLOUR,
        relief="flat",
        borderwidth=0,
        anchor="w",
        padx=18,
        pady=9
    )

    logout_button.pack(
        side="bottom",
        fill="x",
        padx=12,
        pady=20
    )


def change_page(root, page, user):

    root.destroy()

    page(user)


def create_page(user, title, selected_page):

    root = tk.Tk()

    root.title(f"Lock IT Down - {title}")

    root.geometry("1100x700")

    root.minsize(950, 620)

    root.configure(
        background=BACKGROUND_COLOUR
    )

    create_manager_sidebar(
        root,
        user,
        selected_page
    )

    content = tk.Frame(
        root,
        background=BACKGROUND_COLOUR
    )

    content.pack(
        side="left",
        fill="both",
        expand=True,
        padx=32,
        pady=28
    )

    return root, content


def open_manager_page(user):

    root, content = create_page(
        user,
        "Manager Dashboard",
        "Dashboard"
    )

    heading = tk.Label(
        content,
        text=f"Welcome, {user.name}",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 20)
    )

    team = employee_team_rows(
        user.user_id
    )

    activity = manager_activity(
        user.user_id
    )

    total_employees = len(team)

    completed = 0

    in_progress = 0

    overdue = 0

    for employee in team:

        if employee["assigned"] > 0 and employee["completed"] == employee["assigned"]:

            completed += 1

        elif employee["progress"] > 0:

            in_progress += 1

        overdue += employee["overdue"] or 0

    summary_label = tk.Label(
        content,
        text=(
            f"Total Employees: {total_employees}        "
            f"Completed: {completed}        "
            f"In Progress: {in_progress}        "
            f"Overdue: {overdue}"
        ),
        font=("Arial", 12, "bold"),
        foreground=PRIMARY_PURPLE,
        background=LIGHT_PURPLE,
        padx=18,
        pady=14
    )

    summary_label.pack(
        fill="x",
        pady=(0, 20)
    )

    columns = (
        "employee",
        "course",
        "status",
        "due_date"
    )

    activity_table = ttk.Treeview(
        content,
        columns=columns,
        show="headings"
    )

    activity_table.heading("employee", text="Employee")
    activity_table.heading("course", text="Course")
    activity_table.heading("status", text="Status")
    activity_table.heading("due_date", text="Due Date")

    for item in activity[:8]:

        activity_table.insert(
            "",
            "end",
            values=(
                item["name"],
                item["title"],
                item["status"],
                item["due_date"] or "-"
            )
        )

    activity_table.pack(
        fill="both",
        expand=True
    )

    root.mainloop()


def open_assign_course_page(user):

    root, content = create_page(
        user,
        "Assign Course",
        "Assign Course"
    )

    heading = tk.Label(
        content,
        text="Assign Course",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 20)
    )

    employees = manager_employees(
        user.user_id
    )

    courses = get_all_courses()

    employee_values = []

    for employee in employees:

        employee_values.append(
            f"{employee['name']} ({employee['email']})"
        )

    course_values = []

    for course in courses:

        course_values.append(
            course[1]
        )

    employee_label = tk.Label(
        content,
        text="Select Employee",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    employee_label.pack(
        anchor="w"
    )

    employee_box = ttk.Combobox(
        content,
        values=employee_values,
        state="readonly"
    )

    employee_box.pack(
        fill="x",
        pady=(5, 15)
    )

    course_label = tk.Label(
        content,
        text="Select Course",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    course_label.pack(
        anchor="w"
    )

    course_box = ttk.Combobox(
        content,
        values=course_values,
        state="readonly"
    )

    course_box.pack(
        fill="x",
        pady=(5, 15)
    )

    due_date_label = tk.Label(
        content,
        text="Due Date (YYYY-MM-DD)",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    due_date_label.pack(
        anchor="w"
    )

    due_date_entry = tk.Entry(
        content,
        font=("Arial", 11)
    )

    due_date_entry.pack(
        fill="x",
        ipady=8,
        pady=(5, 15)
    )

    status_label = tk.Label(
        content,
        text="",
        font=("Arial", 9),
        foreground="#B42318",
        background=BACKGROUND_COLOUR
    )

    status_label.pack(
        pady=10
    )

    def assign_selected_course():

        if employee_box.current() == -1 or course_box.current() == -1:

            status_label.config(
                text="Select an employee and course."
            )

            return

        try:

            datetime.strptime(
                due_date_entry.get(),
                "%Y-%m-%d"
            )

        except ValueError:

            status_label.config(
                text="Enter the due date as YYYY-MM-DD."
            )

            return

        selected_due_date = datetime.strptime(
            due_date_entry.get(),
            "%Y-%m-%d"
        ).date()

        if selected_due_date < date.today():

            status_label.config(
                text="The due date cannot be in the past."
            )

            return

        employee_id = employees[
            employee_box.current()
        ]["user_id"]

        course_id = courses[
            course_box.current()
        ][0]

        try:

            assign_course(
                employee_id,
                course_id,
                user.user_id,
                due_date_entry.get()
            )

            status_label.config(
                text="The course was assigned successfully.",
                foreground="#067647"
            )

        except Exception:

            status_label.config(
                text="The course could not be assigned. It may already be assigned."
            )

    assign_button = tk.Button(
        content,
        text="Assign Course",
        command=assign_selected_course,
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        relief="flat",
        borderwidth=0,
        padx=20,
        pady=10
    )

    assign_button.pack(
        anchor="e"
    )

    root.mainloop()


def open_employees_page(user):

    root, content = create_page(
        user,
        "Employees",
        "Employees"
    )

    heading = tk.Label(
        content,
        text="Employee List",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 20)
    )

    columns = (
        "name",
        "assigned",
        "completed",
        "progress",
        "overdue"
    )

    employee_table = ttk.Treeview(
        content,
        columns=columns,
        show="headings"
    )

    employee_table.heading("name", text="Employee")
    employee_table.heading("assigned", text="Assigned")
    employee_table.heading("completed", text="Completed")
    employee_table.heading("progress", text="Progress")
    employee_table.heading("overdue", text="Overdue")

    for employee in employee_team_rows(user.user_id):

        employee_table.insert(
            "",
            "end",
            values=(
                employee["name"],
                employee["assigned"],
                employee["completed"] or 0,
                f"{employee['progress']}%",
                employee["overdue"] or 0
            )
        )

    employee_table.pack(
        fill="both",
        expand=True
    )

    root.mainloop()


def open_reports_page(user):

    root, content = create_page(
        user,
        "Reports",
        "Reports"
    )

    heading = tk.Label(
        content,
        text="Team Report",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 20)
    )

    columns = (
        "employee",
        "course",
        "progress",
        "status",
        "due_date"
    )

    report_table = ttk.Treeview(
        content,
        columns=columns,
        show="headings"
    )

    report_table.heading("employee", text="Employee")
    report_table.heading("course", text="Course")
    report_table.heading("progress", text="Progress")
    report_table.heading("status", text="Status")
    report_table.heading("due_date", text="Due Date")

    for item in manager_activity(user.user_id):

        report_table.insert(
            "",
            "end",
            values=(
                item["name"],
                item["title"],
                f"{item['progress_percent']}%",
                item["status"],
                item["due_date"] or "-"
            )
        )

    report_table.pack(
        fill="both",
        expand=True
    )

    def export_report():

        file_path = filedialog.asksaveasfilename(
            parent=root,
            defaultextension=".csv",
            filetypes=(("CSV files", "*.csv"),),
            initialfile="big_dave_training_report.csv"
        )

        if file_path == "":

            return

        with open(file_path, "w", newline="", encoding="utf-8") as report_file:

            writer = csv.writer(report_file)

            writer.writerow((
                "Employee",
                "Course",
                "Progress",
                "Status",
                "Due Date"
            ))

            for item in report_table.get_children():

                writer.writerow(
                    report_table.item(item)["values"]
                )

        messagebox.showinfo(
            "Report Exported",
            "The report was exported successfully.",
            parent=root
        )

    export_button = tk.Button(
        content,
        text="Export Report",
        command=export_report,
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        relief="flat",
        padx=18,
        pady=9
    )

    export_button.pack(
        anchor="e",
        pady=(12, 0)
    )

    root.mainloop()


def open_team_progress_page(user):

    open_employees_page(user)
