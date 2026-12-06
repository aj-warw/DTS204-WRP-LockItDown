import tkinter as tk
from tkinter import messagebox, ttk

from db import (
    get_user_enrolments,
    get_user_training_summary,
    get_user_rewards,
    get_quiz_attempt_history
)


BACKGROUND_COLOUR = "#FFFFFF"
SIDEBAR_COLOUR = "#FFFFFF"
PRIMARY_PURPLE = "#7A3FF2"
DARK_PURPLE = "#4D2397"
LIGHT_PURPLE = "#F3EAFD"
TEXT_COLOUR = "#1F1630"
SECONDARY_TEXT_COLOUR = "#6B6474"
BORDER_COLOUR = "#DDD5E7"
BUTTON_HOVER_COLOUR = "#6930DB"


# ---------------------------------------------------------
# NAVIGATION
# ---------------------------------------------------------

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


def open_training(root, user):

    from ui.training import open_my_training_page

    root.destroy()

    open_my_training_page(user)


def open_available_modules(root, user):

    from ui.training import open_available_modules_page

    root.destroy()

    open_available_modules_page(user)


def open_progress(root, user):

    root.destroy()

    open_my_progress_page(user)


def open_achievements(root, user):

    root.destroy()

    open_achievements_page(user)


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------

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
        pady=9,
        cursor="hand2"
    )

    button.pack(
        fill="x",
        padx=12,
        pady=3
    )

    return button


def create_employee_sidebar(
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
        lambda: return_to_dashboard(
            root,
            user
        ),
        selected=selected_page == "Dashboard"
    )

    create_sidebar_button(
        sidebar,
        "◦ My Training",
        lambda: open_training(
            root,
            user
        ),
        selected=selected_page == "My Training"
    )

    create_sidebar_button(
        sidebar,
        "◦ Available Modules",
        lambda: open_available_modules(
            root,
            user
        ),
        selected=selected_page == "Available Modules"
    )

    create_sidebar_button(
        sidebar,
        "◦ My Progress",
        lambda: open_progress(
            root,
            user
        ),
        selected=selected_page == "My Progress"
    )

    create_sidebar_button(
        sidebar,
        "◦ Achievements",
        lambda: open_achievements(
            root,
            user
        ),
        selected=selected_page == "Achievements"
    )

    logout_button = tk.Button(
        sidebar,
        text="↪ Logout",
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


def return_to_dashboard(root, user):

    root.destroy()

    open_employee_page(user)


# ---------------------------------------------------------
# EMPLOYEE DASHBOARD
# ---------------------------------------------------------

def open_employee_page(user):

    root = tk.Tk()

    root.title("Lock IT Down - Employee Dashboard")

    root.geometry("1100x700")

    root.minsize(950, 620)

    root.configure(
        background=BACKGROUND_COLOUR
    )

    create_employee_sidebar(
        root,
        user,
        "Dashboard"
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
            "The employee dashboard information could not be loaded.",
            parent=root
        )

    summary_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    summary_frame.pack(
        fill="x",
        pady=(0, 24)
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
        padx=(0, 10)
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

    progress_bar = ttk.Progressbar(
        progress_card,
        orient="horizontal",
        mode="determinate",
        maximum=100,
        value=summary["overall_progress"]
    )

    progress_bar.pack(
        fill="x",
        padx=18,
        pady=(0, 5)
    )

    progress_label = tk.Label(
        progress_card,
        text=f"{summary['overall_progress']}%",
        font=("Arial", 10, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR
    )

    progress_label.pack(
        anchor="e",
        padx=18,
        pady=(0, 15)
    )

    achievement_card = tk.Frame(
        summary_frame,
        background=BACKGROUND_COLOUR,
        highlightbackground=BORDER_COLOUR,
        highlightthickness=1
    )

    achievement_card.pack(
        side="left",
        fill="both",
        expand=True,
        padx=(10, 0)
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

    achievement_text = tk.Label(
        achievement_card,
        text=(
            f"{len(rewards)} badges    "
            f"{summary['points']} points"
        ),
        font=("Arial", 13, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR
    )

    achievement_text.pack(
        anchor="w",
        padx=18,
        pady=(0, 22)
    )

    training_title = tk.Label(
        content,
        text="My Assigned Training",
        font=("Arial", 15, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    training_title.pack(
        anchor="w",
        pady=(0, 10)
    )

    columns = (
        "course",
        "due_date",
        "status",
        "progress"
    )

    training_table = ttk.Treeview(
        content,
        columns=columns,
        show="headings",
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
        width=140,
        anchor="center"
    )

    training_table.column(
        "status",
        width=140,
        anchor="center"
    )

    training_table.column(
        "progress",
        width=100,
        anchor="center"
    )

    for enrolment in enrolments[:5]:

        training_table.insert(
            "",
            "end",
            values=(
                enrolment[2],
                enrolment[3] or "-",
                enrolment[4],
                f"{enrolment[5]}%"
            )
        )

    training_table.pack(
        fill="both",
        expand=True
    )

    view_button = tk.Button(
        content,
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

    view_button.pack(
        anchor="e",
        pady=(15, 0)
    )

    root.mainloop()


# ---------------------------------------------------------
# MY PROGRESS PAGE
# ---------------------------------------------------------

def open_my_progress_page(user):

    root = tk.Tk()

    root.title("Lock IT Down - My Progress")

    root.geometry("1100x700")

    root.minsize(950, 620)

    root.configure(
        background=BACKGROUND_COLOUR
    )

    create_employee_sidebar(
        root,
        user,
        "My Progress"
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

    heading = tk.Label(
        content,
        text="My Progress",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 20)
    )

    try:

        summary = get_user_training_summary(
            user.user_id
        )

        enrolments = get_user_enrolments(
            user.user_id
        )

    except Exception:

        summary = {
            "assigned_courses": 0,
            "overall_progress": 0,
            "points": 0,
            "completed_courses": 0,
            "average_score": 0
        }

        enrolments = []

    summary_text = tk.Label(
        content,
        text=(
            f"Completed: {summary.get('completed_courses', 0)} / "
            f"{summary.get('assigned_courses', 0)}        "
            f"Average Score: {summary.get('average_score', 0)}%        "
            f"Points: {summary.get('points', 0)}"
        ),
        font=("Arial", 12, "bold"),
        foreground=PRIMARY_PURPLE,
        background=LIGHT_PURPLE,
        padx=18,
        pady=14
    )

    summary_text.pack(
        fill="x",
        pady=(0, 18)
    )

    columns = (
        "course",
        "score",
        "status",
        "updated"
    )

    progress_table = ttk.Treeview(
        content,
        columns=columns,
        show="headings"
    )

    progress_table.heading("course", text="Course")
    progress_table.heading("score", text="Score")
    progress_table.heading("status", text="Status")
    progress_table.heading("updated", text="Updated")

    for enrolment in enrolments:

        score = enrolment[8] if len(enrolment) > 8 else "-"

        updated = enrolment[9] if len(enrolment) > 9 else "-"

        progress_table.insert(
            "",
            "end",
            values=(
                enrolment[2],
                score or "-",
                enrolment[4],
                updated or "-"
            )
        )

    progress_table.pack(
        fill="both",
        expand=True
    )

    def show_quiz_history():

        history_window = tk.Toplevel(root)

        history_window.title("Quiz Attempt History")

        history_window.geometry("750x450")

        columns = (
            "course",
            "score",
            "percentage",
            "result",
            "attempted"
        )

        history_table = ttk.Treeview(
            history_window,
            columns=columns,
            show="headings"
        )

        for column, title in (
            ("course", "Course"),
            ("score", "Score"),
            ("percentage", "Percentage"),
            ("result", "Result"),
            ("attempted", "Attempted")
        ):

            history_table.heading(
                column,
                text=title
            )

        for attempt in get_quiz_attempt_history(user.user_id):

            history_table.insert(
                "",
                "end",
                values=(
                    attempt[0],
                    f"{attempt[1]}/{attempt[2]}",
                    f"{attempt[3]}%",
                    attempt[4],
                    attempt[5]
                )
            )

        history_table.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

    history_button = tk.Button(
        content,
        text="View Quiz Attempt History",
        command=show_quiz_history,
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        relief="flat",
        padx=18,
        pady=9
    )

    history_button.pack(
        anchor="e",
        pady=(12, 0)
    )

    root.mainloop()


# ---------------------------------------------------------
# ACHIEVEMENTS PAGE
# ---------------------------------------------------------

def open_achievements_page(user):

    root = tk.Tk()

    root.title("Lock IT Down - Achievements")

    root.geometry("1100x700")

    root.minsize(950, 620)

    root.configure(
        background=BACKGROUND_COLOUR
    )

    create_employee_sidebar(
        root,
        user,
        "Achievements"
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

    heading = tk.Label(
        content,
        text="Achievements",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 20)
    )

    try:

        rewards = get_user_rewards(
            user.user_id
        )

        summary = get_user_training_summary(
            user.user_id
        )

    except Exception:

        rewards = []

        summary = {
            "points": 0
        }

    points_label = tk.Label(
        content,
        text=f"Total Points: {summary['points']}",
        font=("Arial", 14, "bold"),
        foreground=PRIMARY_PURPLE,
        background=LIGHT_PURPLE,
        padx=18,
        pady=14
    )

    points_label.pack(
        fill="x",
        pady=(0, 18)
    )

    if not rewards:

        empty_label = tk.Label(
            content,
            text="No achievements have been earned yet.",
            font=("Arial", 11),
            foreground=SECONDARY_TEXT_COLOUR,
            background=BACKGROUND_COLOUR
        )

        empty_label.pack(
            pady=50
        )

    else:

        for reward in rewards:

            reward_card = tk.Frame(
                content,
                background=BACKGROUND_COLOUR,
                highlightbackground=BORDER_COLOUR,
                highlightthickness=1
            )

            reward_card.pack(
                fill="x",
                pady=8
            )

            reward_title = tk.Label(
                reward_card,
                text=reward[0],
                font=("Arial", 12, "bold"),
                foreground=DARK_PURPLE,
                background=BACKGROUND_COLOUR
            )

            reward_title.pack(
                anchor="w",
                padx=18,
                pady=(14, 5)
            )

            reward_details = tk.Label(
                reward_card,
                text=(
                    f"Points required: {reward[1]}    "
                    f"Earned: {reward[2]}"
                ),
                font=("Arial", 9),
                foreground=SECONDARY_TEXT_COLOUR,
                background=BACKGROUND_COLOUR
            )

            reward_details.pack(
                anchor="w",
                padx=18,
                pady=(0, 14)
            )

    root.mainloop()
