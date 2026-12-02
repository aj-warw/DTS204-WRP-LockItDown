import tkinter as tk
from tkinter import ttk, messagebox

from db import (
    get_user_enrolments,
    get_user_training_summary,
    get_user_rewards
)

BACKGROUND_COLOUR = "#FFFFFF"
SIDEBAR_COLOUR = "#FFFFFF"
PRIMARY_PURPLE = "#7A3FF2"
DARK_PURPLE = "#4D2397"
LIGHT_PURPLE = "#E8DDFB"
TABLE_HEADER = "#F3EAFD"
TEXT_COLOUR = "#1F1630"
SECONDARY_TEXT_COLOUR = "#6B6474"
BORDER_COLOUR = "#DDD5E7"
BUTTON_HOVER_COLOUR = "#6930DB"


# NAVIGATION

def logout(root):
    """
    Ends the current interface session and returns to Login.
    """

    from ui.login import open_login_page

    root.destroy()
    open_login_page()


def open_training(root, user):
    """
    Opens the employee training page once that page has been created.
    """

    messagebox.showinfo(
        "My Training",
        "The My Training page will be connected on the next relevant screen.",
        parent=root
    )


def open_available_modules(root, user):
    """
    Opens the Available Training Modules page.
    """

    try:
        from ui.training import open_available_modules_page

        root.destroy()
        open_available_modules_page(user)

    except (ImportError, AttributeError):
        messagebox.showinfo(
            "Available Modules",
            "The Available Modules page has not been created yet.",
            parent=root
        )


def open_progress(root, user):
    """
    Opens the employee progress page once implemented.
    """

    messagebox.showinfo(
        "My Progress",
        "The My Progress page will be connected when that page is created.",
        parent=root
    )


def open_achievements(root, user):
    """
    Opens achievements once the dedicated page has been implemented.
    """

    messagebox.showinfo(
        "Achievements",
        "Your achievements are currently summarised on the dashboard.",
        parent=root
    )


# ---------------------------------------------------------
# REUSABLE UI FUNCTIONS
# ---------------------------------------------------------

def create_sidebar_button(
    parent,
    text,
    command,
    selected=False
):
    """
    Creates one navigation button matching the wireframe sidebar.
    """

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
        font=("Arial", 10, "bold" if selected else "normal"),
        foreground=foreground,
        background=background,
        activeforeground="#FFFFFF",
        activebackground=PRIMARY_PURPLE,
        relief="flat",
        borderwidth=0,
        anchor="w",
        padx=18,
        pady=9,
        cursor="hand2"
    )

    button.pack(
        fill="x",
        padx=12,
        pady=3
    )

    return button


def create_stat_card(parent, title, value):
    """
    Creates one of the summary cards used by the dashboard.
    """

    card = tk.Frame(
        parent,
        background=BACKGROUND_COLOUR,
        highlightbackground=BORDER_COLOUR,
        highlightthickness=1
    )

    title_label = tk.Label(
        card,
        text=title,
        font=("Arial", 10, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )
    title_label.pack(
        anchor="w",
        padx=18,
        pady=(15, 7)
    )

    value_label = tk.Label(
        card,
        text=value,
        font=("Arial", 17, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR
    )
    value_label.pack(
        anchor="w",
        padx=18,
        pady=(0, 15)
    )

    return card


def format_due_date(due_date):
    """
    Converts ISO YYYY-MM-DD dates to DD/MM/YYYY for the interface.
    """

    if not due_date:
        return "-"

    try:
        year, month, day = due_date.split("-")
        return f"{day}/{month}/{year}"

    except ValueError:
        return due_date


# ---------------------------------------------------------
# EMPLOYEE DASHBOARD
# ---------------------------------------------------------

def open_employee_page(user):

    root = tk.Tk()

    root.title("Lock IT Down - Employee Dashboard")
    root.geometry("1100x700")
    root.minsize(950, 620)
    root.configure(background=BACKGROUND_COLOUR)

    # -----------------------------------------------------
    # SIDEBAR
    # -----------------------------------------------------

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
        text="EMPLOYEE",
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
        lambda: None,
        selected=True
    )

    create_sidebar_button(
        sidebar,
        "◦  My Training",
        lambda: open_training(root, user)
    )

    create_sidebar_button(
        sidebar,
        "◦  Available Modules",
        lambda: open_available_modules(root, user)
    )

    create_sidebar_button(
        sidebar,
        "◦  My Progress",
        lambda: open_progress(root, user)
    )

    create_sidebar_button(
        sidebar,
        "◦  Achievements",
        lambda: open_achievements(root, user)
    )

    logout_button = tk.Button(
        sidebar,
        text="↪  Logout",
        command=lambda: logout(root),
        font=("Arial", 10),
        foreground=TEXT_COLOUR,
        background=SIDEBAR_COLOUR,
        activeforeground=PRIMARY_PURPLE,
        activebackground=SIDEBAR_COLOUR,
        relief="flat",
        borderwidth=0,
        anchor="w",
        padx=18,
        pady=9,
        cursor="hand2"
    )

    logout_button.pack(
        side="bottom",
        fill="x",
        padx=12,
        pady=20
    )

    # -----------------------------------------------------
    # MAIN CONTENT
    # -----------------------------------------------------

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

    welcome_label = tk.Label(
        content,
        text=f"Welcome, {user.name}",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    welcome_label.pack(
        anchor="w",
        pady=(0, 22)
    )

    # -----------------------------------------------------
    # LOAD REAL DATABASE INFORMATION
    # -----------------------------------------------------

    try:
        summary = get_user_training_summary(
            user.user_id
        )

        enrolments = get_user_enrolments(
            user.user_id
        )

        rewards = get_user_rewards(
            user.user_id
        )

    except Exception:
        summary = {
            "assigned_courses": 0,
            "overall_progress": 0,
            "points": 0
        }

        enrolments = []
        rewards = []

        messagebox.showerror(
            "Dashboard Error",
            "Some training information could not be loaded.",
            parent=root
        )

    # -----------------------------------------------------
    # SUMMARY AREA
    # -----------------------------------------------------

    summary_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    summary_frame.pack(
        fill="x",
        pady=(0, 25)
    )

    progress_card = tk.Frame(
        summary_frame,
        background=BACKGROUND_COLOUR,
        highlightbackground=BORDER_COLOUR,
        highlightthickness=1
    )

    progress_card.pack(
        side="left",
        fill="both",
        expand=True,
        padx=(0, 12)
    )

    progress_title = tk.Label(
        progress_card,
        text="Overall Progress",
        font=("Arial", 10, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    progress_title.pack(
        anchor="w",
        padx=18,
        pady=(15, 8)
    )

    progress_row = tk.Frame(
        progress_card,
        background=BACKGROUND_COLOUR
    )

    progress_row.pack(
        fill="x",
        padx=18,
        pady=(0, 17)
    )

    overall_progress = summary["overall_progress"]

    style = ttk.Style()

    style.configure(
        "Purple.Horizontal.TProgressbar",
        troughcolor=LIGHT_PURPLE,
        background=PRIMARY_PURPLE,
        bordercolor=LIGHT_PURPLE,
        lightcolor=PRIMARY_PURPLE,
        darkcolor=PRIMARY_PURPLE
    )

    progress_bar = ttk.Progressbar(
        progress_row,
        orient="horizontal",
        mode="determinate",
        maximum=100,
        value=overall_progress,
        style="Purple.Horizontal.TProgressbar"
    )

    progress_bar.pack(
        side="left",
        fill="x",
        expand=True
    )

    progress_percentage = tk.Label(
        progress_row,
        text=f"{overall_progress}%",
        font=("Arial", 10, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    progress_percentage.pack(
        side="left",
        padx=(10, 0)
    )

    # -----------------------------------------------------
    # ACHIEVEMENTS CARD
    # -----------------------------------------------------

    achievement_card = tk.Frame(
        summary_frame,
        background=BACKGROUND_COLOUR,
        highlightbackground=BORDER_COLOUR,
        highlightthickness=1,
        width=260
    )

    achievement_card.pack(
        side="left",
        fill="both",
        padx=(12, 0)
    )

    achievement_title = tk.Label(
        achievement_card,
        text="Achievements",
        font=("Arial", 10, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    achievement_title.pack(
        anchor="w",
        padx=18,
        pady=(15, 8)
    )

    reward_count = len(rewards)

    achievement_text = tk.Label(
        achievement_card,
        text=(
            f"★ {reward_count} badge"
            f"{'' if reward_count == 1 else 's'}    "
            f"🏆 {summary['points']} pts"
        ),
        font=("Arial", 11, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR
    )

    achievement_text.pack(
        anchor="w",
        padx=18,
        pady=(0, 17)
    )

    # -----------------------------------------------------
    # ASSIGNED TRAINING
    # -----------------------------------------------------

    training_heading = tk.Label(
        content,
        text="My Assigned Training",
        font=("Arial", 15, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    training_heading.pack(
        anchor="w",
        pady=(0, 10)
    )

    table_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    table_frame.pack(
        fill="both",
        expand=True
    )

    style.configure(
        "Training.Treeview",
        font=("Arial", 10),
        rowheight=34,
        background="#FFFFFF",
        fieldbackground="#FFFFFF",
        foreground=TEXT_COLOUR
    )

    style.configure(
        "Training.Treeview.Heading",
        font=("Arial", 10, "bold"),
        foreground=DARK_PURPLE,
        background=TABLE_HEADER
    )

    columns = (
        "course",
        "due_date",
        "status",
        "progress"
    )

    training_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        style="Training.Treeview",
        height=9
    )

    training_table.heading(
        "course",
        text="Course"
    )

    training_table.heading(
        "due_date",
        text="Due Date"
    )

    training_table.heading(
        "status",
        text="Status"
    )

    training_table.heading(
        "progress",
        text="Progress"
    )

    training_table.column(
        "course",
        width=280,
        anchor="w"
    )

    training_table.column(
        "due_date",
        width=150,
        anchor="center"
    )

    training_table.column(
        "status",
        width=150,
        anchor="center"
    )

    training_table.column(
        "progress",
        width=120,
        anchor="center"
    )

    training_table.pack(
        fill="both",
        expand=True
    )

    # Only show the first few assignments on the dashboard.
    # The full list belongs on My Training.
    for enrolment in enrolments[:5]:

        course_title = enrolment[2]
        due_date = format_due_date(enrolment[3])
        status = enrolment[4]
        progress = enrolment[5]

        training_table.insert(
            "",
            "end",
            values=(
                course_title,
                due_date,
                status,
                f"{progress}%"
            )
        )

    # -----------------------------------------------------
    # EMPTY STATE
    # -----------------------------------------------------

    if not enrolments:

        training_table.insert(
            "",
            "end",
            values=(
                "No training assigned",
                "-",
                "-",
                "-"
            )
        )

    # -----------------------------------------------------
    # VIEW ALL TRAINING BUTTON
    # -----------------------------------------------------

    button_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    button_frame.pack(
        fill="x",
        pady=(15, 0)
    )

    view_training_button = tk.Button(
        button_frame,
        text="View All Training",
        command=lambda: open_training(
            root,
            user
        ),
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        activeforeground="#FFFFFF",
        activebackground=BUTTON_HOVER_COLOUR,
        relief="flat",
        borderwidth=0,
        padx=22,
        pady=10,
        cursor="hand2"
    )

    view_training_button.pack(
        side="right"
    )

    view_training_button.bind(
        "<Enter>",
        lambda event: view_training_button.config(
            background=BUTTON_HOVER_COLOUR
        )
    )

    view_training_button.bind(
        "<Leave>",
        lambda event: view_training_button.config(
            background=PRIMARY_PURPLE
        )
    )

    root.mainloop()
