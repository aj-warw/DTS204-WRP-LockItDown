import tkinter as tk
from tkinter import messagebox, ttk
from datetime import date

from db import (
    get_all_courses,
    get_user_enrolments,
    get_user_training_summary,
    get_user_rewards,
    get_course,
    get_course_lessons,
    get_user_course_enrolment,
    get_completed_lesson_ids,
    get_course_quiz_questions,
    get_question_options,
    create_lesson_progress,
    create_quiz_attempt,
    update_enrolment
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


# NAVIGATION

def return_to_dashboard(root, user):
    from ui.employee import open_employee_page

    root.destroy()
    open_employee_page(user)


def logout(root):
    from ui.login import open_login_page

    root.destroy()
    open_login_page()

# SIDEBAR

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

# COURSE DISPLAY

def course_is_assigned(course_id, enrolments):
    """
    Checks whether the employee already has an enrolment for a course.
    """

    for enrolment in enrolments:

        enrolment_course_id = enrolment[1]

        if enrolment_course_id == course_id:
            return True

    return False


def open_course_details(
    root,
    user,
    course
):
    """
    Displays information about the selected course.

    Later, this can route into the individual course/lesson screen.
    """

    course_id = course[0]
    title = course[1]
    description = course[2]
    duration = course[3]
    points = course[4]

    messagebox.showinfo(
        title,
        (
            f"{description or 'No description available.'}\n\n"
            f"Duration: {duration}\n"
            f"Reward: {points} points"
        ),
        parent=root
    )


def create_course_card(
    parent,
    root,
    user,
    course,
    assigned
):
    """
    Creates one training module card.
    """

    course_id = course[0]
    title = course[1]
    description = course[2]
    duration = course[3]
    points = course[4]

    card = tk.Frame(
        parent,
        background=BACKGROUND_COLOUR,
        highlightbackground=BORDER_COLOUR,
        highlightthickness=1
    )

# COURSE TITLE

    title_label = tk.Label(
        card,
        text=title,
        font=("Arial", 13, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR,
        anchor="w"
    )

    title_label.pack(
        fill="x",
        padx=18,
        pady=(17, 6)
    )

# DESCRIPTION

    description_label = tk.Label(
        card,
        text=description or "No course description available.",
        font=("Arial", 9),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        justify="left",
        anchor="w",
        wraplength=310
    )

    description_label.pack(
        fill="x",
        padx=18,
        pady=(0, 14)
    )

# COURSE INFORMATION

    information_frame = tk.Frame(
        card,
        background=BACKGROUND_COLOUR
    )

    information_frame.pack(
        fill="x",
        padx=18,
        pady=(0, 14)
    )

    duration_label = tk.Label(
        information_frame,
        text=f"Duration: {duration}",
        font=("Arial", 9),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    duration_label.pack(
        side="left"
    )

    points_label = tk.Label(
        information_frame,
        text=f"{points} pts",
        font=("Arial", 9, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR
    )

    points_label.pack(
        side="right"
    )

# STATUS

    bottom_frame = tk.Frame(
        card,
        background=BACKGROUND_COLOUR
    )

    bottom_frame.pack(
        fill="x",
        padx=18,
        pady=(0, 17)
    )

    if assigned:

        assigned_label = tk.Label(
            bottom_frame,
            text="Assigned",
            font=("Arial", 9, "bold"),
            foreground=DARK_PURPLE,
            background=LIGHT_PURPLE,
            padx=12,
            pady=6
        )

        assigned_label.pack(
            side="left"
        )

    view_button = tk.Button(
        bottom_frame,
        text="View Module",
        command=lambda: open_course_details(
            root,
            user,
            course
        ),
        font=("Arial", 9, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        activeforeground="#FFFFFF",
        activebackground=BUTTON_HOVER_COLOUR,
        relief="flat",
        borderwidth=0,
        padx=15,
        pady=7,
        cursor="hand2"
    )

    view_button.pack(
        side="right"
    )

    view_button.bind(
        "<Enter>",
        lambda event: view_button.config(
            background=BUTTON_HOVER_COLOUR
        )
    )

    view_button.bind(
        "<Leave>",
        lambda event: view_button.config(
            background=PRIMARY_PURPLE
        )
    )

    return card


# AVAILABLE MODULES

def open_available_modules_page(user):

    root = tk.Tk()

    root.title(
        "Lock IT Down - Available Training Modules"
    )

    root.geometry("1100x700")
    root.minsize(950, 620)

    root.configure(
        background=BACKGROUND_COLOUR
    )

    # SIDEBAR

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
        )
    )

    create_sidebar_button(
    sidebar,
    "◦  My Training",
    lambda: (
        root.destroy(),
        open_my_training_page(user)
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  Available Modules",
        lambda: None,
        selected=True
    )

    create_sidebar_button(
        sidebar,
        "◦  My Progress",
        lambda: messagebox.showinfo(
            "My Progress",
            "The My Progress page will be connected separately.",
            parent=root
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  Achievements",
        lambda: messagebox.showinfo(
            "Achievements",
            "The Achievements page will be connected separately.",
            parent=root
        )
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

# MAIN CONTENT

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
        text="Available Training Modules",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w"
    )

    subtitle = tk.Label(
        content,
        text=(
            "Explore the cybersecurity training modules "
            "available on Lock IT Down."
        ),
        font=("Arial", 10),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    subtitle.pack(
        anchor="w",
        pady=(5, 20)
    )

# LOAD DATABASE INFORMATION

    try:

        courses = get_all_courses()

        enrolments = get_user_enrolments(
            user.user_id
        )

    except Exception:

        courses = []
        enrolments = []

        messagebox.showerror(
            "Training Error",
            "The available training modules could not be loaded.",
            parent=root
        )

# COURSE GRID

    course_container = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    course_container.pack(
        fill="both",
        expand=True
    )

    course_container.grid_columnconfigure(
        0,
        weight=1
    )

    course_container.grid_columnconfigure(
        1,
        weight=1
    )

    if not courses:

        empty_label = tk.Label(
            course_container,
            text="No training modules are currently available.",
            font=("Arial", 11),
            foreground=SECONDARY_TEXT_COLOUR,
            background=BACKGROUND_COLOUR
        )

        empty_label.grid(
            row=0,
            column=0,
            columnspan=2,
            pady=50
        )

    else:

        for index, course in enumerate(courses):

            course_id = course[0]

            assigned = course_is_assigned(
                course_id,
                enrolments
            )

            card = create_course_card(
                course_container,
                root,
                user,
                course,
                assigned
            )

            row = index // 2
            column = index % 2

            card.grid(
                row=row,
                column=column,
                sticky="nsew",
                padx=8,
                pady=8
            )

    root.mainloop()

# TRAINING PAGE

def format_training_date(due_date):
    """
    Converts a database date from YYYY-MM-DD into DD/MM/YYYY.
    """

    if not due_date:
        return "No deadline"

    try:
        year, month, day = due_date.split("-")
        return f"{day}/{month}/{year}"

    except ValueError:
        return due_date


def get_status_colour(status):
    """
    Returns a suitable colour for the enrolment status.
    """

    normalised_status = status.strip().lower()

    if normalised_status in ("complete", "completed"):
        return "#067647"

    if normalised_status == "in progress":
        return PRIMARY_PURPLE

    if normalised_status == "overdue":
        return "#B42318"

    return SECONDARY_TEXT_COLOUR

def open_assigned_course(root, user, course_id):
    root.destroy()

    open_module_content_page(
        user,
        course_id
    )

    try:
        course = next(
            (item for item in get_all_courses() if item[0] == course_id),
            None
        )

        if course is None:
            messagebox.showerror(
                "Course Error",
                "The selected course could not be found.",
                parent=root
            )
            return

        messagebox.showinfo(
            "Training Course",
            (
                f"{course[1]}\n\n"
                "The lesson interface for this course will open here "
                "once the course content page has been implemented."
            ),
            parent=root
        )

    except Exception:
        messagebox.showerror(
            "Course Error",
            "The selected course could not be opened.",
            parent=root
        )

def open_my_training_page(user):

    root = tk.Tk()

    root.title("Lock IT Down - My Training")
    root.geometry("1100x700")
    root.minsize(950, 620)
    root.configure(background=BACKGROUND_COLOUR)

# SIDEBAR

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
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  My Training",
        lambda: None,
        selected=True
    )

    create_sidebar_button(
        sidebar,
        "◦  Available Modules",
        lambda: (
            root.destroy(),
            open_available_modules_page(user)
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  My Progress",
        lambda: messagebox.showinfo(
            "My Progress",
            "The My Progress page will be connected separately.",
            parent=root
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  Achievements",
        lambda: messagebox.showinfo(
            "Achievements",
            "The Achievements page will be connected separately.",
            parent=root
        )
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

# MAIN CONTENT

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
        text="My Training",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w"
    )

    subtitle = tk.Label(
        content,
        text="View and continue your assigned cybersecurity training.",
        font=("Arial", 10),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    subtitle.pack(
        anchor="w",
        pady=(5, 22)
    )

# RETRIEVE EMPLOYEE TRAINING

    try:
        enrolments = get_user_enrolments(
            user.user_id
        )

    except Exception:
        enrolments = []

        messagebox.showerror(
            "Training Error",
            "Your assigned training could not be loaded.",
            parent=root
        )

# SUMMARY BAR

    filter_frame = tk.Frame(
        content,
        background=LIGHT_PURPLE
    )

    filter_frame.pack(
        fill="x",
        pady=(0, 18)
    )

    training_count = len(enrolments)

    count_label = tk.Label(
        filter_frame,
        text=(
            f"{training_count} assigned course"
            f"{'' if training_count == 1 else 's'}"
        ),
        font=("Arial", 10, "bold"),
        foreground=DARK_PURPLE,
        background=LIGHT_PURPLE
    )

    count_label.pack(
        side="left",
        padx=16,
        pady=11
    )

# TRAINING LIST

    training_container = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    training_container.pack(
        fill="both",
        expand=True
    )

    if not enrolments:

        empty_title = tk.Label(
            training_container,
            text="No training assigned",
            font=("Arial", 14, "bold"),
            foreground=DARK_PURPLE,
            background=BACKGROUND_COLOUR
        )

        empty_title.pack(
            pady=(70, 8)
        )

        empty_message = tk.Label(
            training_container,
            text=(
                "You currently have no assigned training. "
                "New courses assigned by your manager will appear here."
            ),
            font=("Arial", 10),
            foreground=SECONDARY_TEXT_COLOUR,
            background=BACKGROUND_COLOUR
        )

        empty_message.pack()

    else:

        for enrolment in enrolments:

            enrolment_id = enrolment[0]
            course_id = enrolment[1]
            course_title = enrolment[2]
            due_date = enrolment[3]
            status = enrolment[4]
            progress = enrolment[5]
            completed_at = enrolment[6]
            points_reward = enrolment[7]

# COURSE CARD

            card = tk.Frame(
                training_container,
                background=BACKGROUND_COLOUR,
                highlightbackground=BORDER_COLOUR,
                highlightthickness=1
            )

            card.pack(
                fill="x",
                pady=(0, 12)
            )

            left_section = tk.Frame(
                card,
                background=BACKGROUND_COLOUR
            )

            left_section.pack(
                side="left",
                fill="both",
                expand=True,
                padx=18,
                pady=15
            )

            title_label = tk.Label(
                left_section,
                text=course_title,
                font=("Arial", 12, "bold"),
                foreground=DARK_PURPLE,
                background=BACKGROUND_COLOUR,
                anchor="w"
            )

            title_label.pack(
                anchor="w"
            )

            details_label = tk.Label(
                left_section,
                text=(
                    f"Due: {format_training_date(due_date)}"
                    f"     •     {points_reward} points"
                ),
                font=("Arial", 9),
                foreground=SECONDARY_TEXT_COLOUR,
                background=BACKGROUND_COLOUR
            )

            details_label.pack(
                anchor="w",
                pady=(5, 10)
            )

# PROGRESS BAR

            progress_row = tk.Frame(
                left_section,
                background=BACKGROUND_COLOUR
            )

            progress_row.pack(
                fill="x"
            )

            progress_bar = ttk.Progressbar(
                progress_row,
                orient="horizontal",
                mode="determinate",
                maximum=100,
                value=progress,
                style="Purple.Horizontal.TProgressbar"
            )

            progress_bar.pack(
                side="left",
                fill="x",
                expand=True
            )

            progress_label = tk.Label(
                progress_row,
                text=f"{progress}%",
                font=("Arial", 9, "bold"),
                foreground=TEXT_COLOUR,
                background=BACKGROUND_COLOUR
            )

            progress_label.pack(
                side="left",
                padx=(10, 0)
            )

            right_section = tk.Frame(
                card,
                background=BACKGROUND_COLOUR
            )

            right_section.pack(
                side="right",
                padx=18,
                pady=15
            )

            status_label = tk.Label(
                right_section,
                text=status,
                font=("Arial", 9, "bold"),
                foreground=get_status_colour(status),
                background=BACKGROUND_COLOUR
            )

            status_label.pack(
                pady=(0, 10)
            )

            # Button wording depends on progress
            if progress >= 100:
                button_text = "Review Course"

            elif progress > 0:
                button_text = "Continue"

            else:
                button_text = "Start Course"

            course_button = tk.Button(
                right_section,
                text=button_text,
                command=lambda selected_course_id=course_id: (
                    open_assigned_course(
                        root,
                        user,
                        selected_course_id
                    )
                ),
                font=("Arial", 9, "bold"),
                foreground="#FFFFFF",
                background=PRIMARY_PURPLE,
                activeforeground="#FFFFFF",
                activebackground=BUTTON_HOVER_COLOUR,
                relief="flat",
                borderwidth=0,
                width=14,
                pady=7,
                cursor="hand2"
            )

            course_button.pack()

            course_button.bind(
                "<Enter>",
                lambda event, button=course_button:
                    button.config(
                        background=BUTTON_HOVER_COLOUR
                    )
            )

            course_button.bind(
                "<Leave>",
                lambda event, button=course_button:
                    button.config(
                        background=PRIMARY_PURPLE
                    )
            )

    root.mainloop()

# ---------------------------------------------------------
# TRAINING MODULE CONTENT PAGE
# ---------------------------------------------------------

def open_module_content_page(user, course_id):

    root = tk.Tk()

    root.title("Lock IT Down - Training Module")
    root.geometry("1100x700")
    root.minsize(950, 620)
    root.configure(background=BACKGROUND_COLOUR)

    # -----------------------------------------------------
    # LOAD COURSE INFORMATION
    # -----------------------------------------------------

    try:
        enrolment = get_user_course_enrolment(
            user.user_id,
            course_id
        )

        lessons = get_course_lessons(course_id)

    except Exception:
        enrolment = None
        lessons = []

        messagebox.showerror(
            "Training Error",
            "The training module could not be loaded.",
            parent=root
        )

    # Prevent an employee from opening an unassigned course
    if enrolment is None:
        messagebox.showerror(
            "Access Denied",
            "This training course has not been assigned to your account.",
            parent=root
        )

        root.destroy()
        open_my_training_page(user)
        return

    enrolment_id = enrolment[0]
    course_title = enrolment[3]
    due_date = enrolment[5]
    enrolment_status = enrolment[6]
    completed_at = enrolment[8]

    try:
        completed_lesson_ids = set(
            get_completed_lesson_ids(
                enrolment_id
            )
        )

    except Exception:
        completed_lesson_ids = set()

    page_state = {
        "current_index": 0,
        "completed_lesson_ids": completed_lesson_ids,
        "status": enrolment_status
    }

    # Resume at the first lesson that has not been completed
    for lesson_index, lesson in enumerate(lessons):

        lesson_id = lesson[0]

        if lesson_id not in completed_lesson_ids:
            page_state["current_index"] = lesson_index
            break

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
        lambda: return_to_dashboard(
            root,
            user
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  My Training",
        lambda: (
            root.destroy(),
            open_my_training_page(user)
        ),
        selected=True
    )

    create_sidebar_button(
        sidebar,
        "◦  Available Modules",
        lambda: (
            root.destroy(),
            open_available_modules_page(user)
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  My Progress",
        lambda: (
            root.destroy(),
            open_my_progress_page(user)
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  Achievements",
        lambda: messagebox.showinfo(
            "Achievements",
            "The Achievements page will be connected separately.",
            parent=root
        )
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

    back_button = tk.Button(
        content,
        text="‹ Back to modules",
        command=lambda: (
            root.destroy(),
            open_my_training_page(user)
        ),
        font=("Arial", 9),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR,
        activeforeground=DARK_PURPLE,
        activebackground=BACKGROUND_COLOUR,
        relief="flat",
        borderwidth=0,
        cursor="hand2"
    )

    back_button.pack(
        anchor="w",
        pady=(0, 10)
    )

    course_heading = tk.Label(
        content,
        text=course_title,
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    course_heading.pack(
        anchor="w"
    )

    lesson_heading = tk.Label(
        content,
        text="",
        font=("Arial", 13, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    lesson_heading.pack(
        anchor="w",
        pady=(6, 16)
    )

    # -----------------------------------------------------
    # EMPTY COURSE STATE
    # -----------------------------------------------------

    if not lessons:

        no_lessons_label = tk.Label(
            content,
            text="No lessons have been added to this course yet.",
            font=("Arial", 11),
            foreground=SECONDARY_TEXT_COLOUR,
            background=BACKGROUND_COLOUR
        )

        no_lessons_label.pack(
            pady=60
        )

        root.mainloop()
        return

    # -----------------------------------------------------
    # PROGRESS
    # -----------------------------------------------------

    progress_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    progress_frame.pack(
        fill="x",
        pady=(0, 22)
    )

    progress_title = tk.Label(
        progress_frame,
        text="Progress",
        font=("Arial", 10, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    progress_title.pack(
        side="left",
        padx=(0, 12)
    )

    progress_bar = ttk.Progressbar(
        progress_frame,
        orient="horizontal",
        mode="determinate",
        maximum=100,
        style="Purple.Horizontal.TProgressbar"
    )

    progress_bar.pack(
        side="left",
        fill="x",
        expand=True
    )

    progress_percentage_label = tk.Label(
        progress_frame,
        text="0%",
        font=("Arial", 10, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR
    )

    progress_percentage_label.pack(
        side="left",
        padx=(12, 0)
    )

    # -----------------------------------------------------
    # LESSON CONTENT
    # -----------------------------------------------------

    lesson_body = tk.Frame(
        content,
        background=BACKGROUND_COLOUR,
        highlightbackground=BORDER_COLOUR,
        highlightthickness=1
    )

    lesson_body.pack(
        fill="both",
        expand=True
    )

    graphic_panel = tk.Frame(
        lesson_body,
        width=235,
        background=LIGHT_PURPLE
    )

    graphic_panel.pack(
        side="left",
        fill="y",
        padx=18,
        pady=18
    )

    graphic_panel.pack_propagate(False)

    graphic_icon = tk.Label(
        graphic_panel,
        text="🛡",
        font=("Arial", 52),
        foreground=PRIMARY_PURPLE,
        background=LIGHT_PURPLE
    )

    graphic_icon.pack(
        pady=(50, 8)
    )

    graphic_title = tk.Label(
        graphic_panel,
        text="Security Challenge",
        font=("Arial", 10, "bold"),
        foreground=DARK_PURPLE,
        background=LIGHT_PURPLE
    )

    graphic_title.pack()

    lesson_content_label = tk.Label(
        lesson_body,
        text="",
        font=("Arial", 11),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        justify="left",
        anchor="nw",
        wraplength=480
    )

    lesson_content_label.pack(
        side="left",
        fill="both",
        expand=True,
        padx=(4, 20),
        pady=20
    )

    # -----------------------------------------------------
    # LESSON NAVIGATION
    # -----------------------------------------------------

    navigation_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    navigation_frame.pack(
        fill="x",
        pady=(18, 0)
    )

    previous_button = tk.Button(
        navigation_frame,
        text="‹ Previous",
        font=("Arial", 10, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR,
        activeforeground=DARK_PURPLE,
        activebackground=BACKGROUND_COLOUR,
        relief="solid",
        borderwidth=1,
        padx=16,
        pady=8,
        cursor="hand2"
    )

    previous_button.pack(
        side="left"
    )

    lesson_counter_label = tk.Label(
        navigation_frame,
        text="",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    lesson_counter_label.pack(
        side="left",
        expand=True
    )

    next_button = tk.Button(
        navigation_frame,
        text="Next ›",
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        activeforeground="#FFFFFF",
        activebackground=BUTTON_HOVER_COLOUR,
        relief="flat",
        borderwidth=0,
        padx=18,
        pady=8,
        cursor="hand2"
    )

    next_button.pack(
        side="right"
    )

    next_button.bind(
        "<Enter>",
        lambda event: next_button.config(
            background=BUTTON_HOVER_COLOUR
        )
    )

    next_button.bind(
        "<Leave>",
        lambda event: next_button.config(
            background=PRIMARY_PURPLE
        )
    )

    # -----------------------------------------------------
    # PAGE LOGIC
    # -----------------------------------------------------

    def calculate_progress():
        """
        Calculates progress using the number of completed lessons.
        """

        all_lesson_ids = {
            lesson[0]
            for lesson in lessons
        }

        completed = len(
            all_lesson_ids
            & page_state["completed_lesson_ids"]
        )

        return round(
            (completed / len(lessons)) * 100
        )

    def save_current_lesson():
        """
        Records the current lesson as completed.
        """

        current_lesson = lessons[
            page_state["current_index"]
        ]

        current_lesson_id = current_lesson[0]

        try:
            if current_lesson_id not in page_state["completed_lesson_ids"]:

                create_lesson_progress(
                    enrolment_id,
                    current_lesson_id,
                    date.today().isoformat()
                )

                page_state["completed_lesson_ids"].add(
                    current_lesson_id
                )

            new_progress = calculate_progress()

            # Completing the lessons does not complete the entire course.
            # The quiz result will mark the enrolment as Completed.
            if page_state["status"].strip().lower() not in (
                "complete",
                "completed"
            ):
                page_state["status"] = "In Progress"

            updated = update_enrolment(
                enrolment_id,
                due_date,
                page_state["status"],
                new_progress,
                completed_at
            )

            return updated

        except Exception:
            messagebox.showerror(
                "Progress Error",
                "Your lesson progress could not be saved.",
                parent=root
            )

            return False

    def display_current_lesson():
        """
        Updates the page with the currently selected lesson.
        """

        current_index = page_state["current_index"]
        current_lesson = lessons[current_index]

        lesson_title = current_lesson[2]
        lesson_content = current_lesson[3]

        lesson_heading.config(
            text=f"Lesson {current_index + 1}: {lesson_title}"
        )

        lesson_content_label.config(
            text=lesson_content
        )

        lesson_counter_label.config(
            text=(
                f"{current_index + 1} / "
                f"{len(lessons)}"
            )
        )

        progress = calculate_progress()

        progress_bar.config(
            value=progress
        )

        progress_percentage_label.config(
            text=f"{progress}%"
        )

        if current_index == 0:
            previous_button.config(
                state="disabled"
            )
        else:
            previous_button.config(
                state="normal"
            )

        if current_index == len(lessons) - 1:
            next_button.config(
                text="Finish Module ›"
            )
        else:
            next_button.config(
                text="Next ›"
            )

    def move_to_next_lesson():
        """
        Saves the lesson and moves to the next one.
        """

        saved = save_current_lesson()

        if not saved:
            return

        if page_state["current_index"] < len(lessons) - 1:

            page_state["current_index"] += 1
            display_current_lesson()

        else:
            display_current_lesson()

            open_quiz = messagebox.askyesno(
                "Module Lessons Complete",
    (
                    "You have completed all lessons in this module.\n\n"
                    "Would you like to start the quiz now?"
    ),
    parent=root
)

if open_quiz:

    root.destroy()

    open_quiz_page(
        user,
        course_id,
        enrolment_id
    )

            # The Quiz page will replace this when it is created.
            # Do not mark the enrolment as Completed here.

    def move_to_previous_lesson():
        """
        Moves backwards without changing lesson completion.
        """

        if page_state["current_index"] > 0:

            page_state["current_index"] -= 1
            display_current_lesson()

    previous_button.config(
        command=move_to_previous_lesson
    )

    next_button.config(
        command=move_to_next_lesson
    )

    root.bind(
        "<Left>",
        lambda event: move_to_previous_lesson()
    )

    root.bind(
        "<Right>",
        lambda event: move_to_next_lesson()
    )

    display_current_lesson()

    root.mainloop()

# ---------------------------------------------------------
# QUIZ SCREEN
# ---------------------------------------------------------

QUIZ_PASS_MARK = 70

# ---------------------------------------------------------
# QUIZ RESULT / FEEDBACK PAGE
# ---------------------------------------------------------

def open_quiz_result_page(
    user,
    course_id,
    score,
    total,
    percentage,
    result,
    answers
):

    root = tk.Tk()

    root.title("Lock IT Down - Quiz Result")
    root.geometry("1100x700")
    root.minsize(950, 620)
    root.configure(background=BACKGROUND_COLOUR)

    passed = result.strip().lower() == "passed"

    if passed:
        result_colour = "#067647"
        result_background = "#ECFDF3"
        result_icon = "✓"
        result_heading = "Well Done!"
        result_message = (
            "You passed the quiz and completed this training course."
        )

    else:
        result_colour = "#B42318"
        result_background = "#FEF3F2"
        result_icon = "!"
        result_heading = "Keep Learning"
        result_message = (
            "You did not reach the pass mark this time. "
            "Review the feedback and try the quiz again."
        )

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
        lambda: return_to_dashboard(
            root,
            user
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  My Training",
        lambda: (
            root.destroy(),
            open_my_training_page(user)
        ),
        selected=True
    )

    create_sidebar_button(
        sidebar,
        "◦  Available Modules",
        lambda: (
            root.destroy(),
            open_available_modules_page(user)
        )
    )

    create_sidebar_button(
        sidebar supplied,
        "◦  My Progress",
        lambda: (
            root.destroy(),
            open_my_progress_page(user)
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  Achievements",
        lambda: messagebox.showinfo(
            "Achievements",
            "The Achievements page will be connected separately.",
            parent=root
        )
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
        padx=45,
        pady=30
    )

    # -----------------------------------------------------
    # RESULT ICON
    # -----------------------------------------------------

    icon_frame = tk.Frame(
        content,
        width=75,
        height=75,
        background=result_colour
    )

    icon_frame.pack(
        pady=(0, 12)
    )

    icon_frame.pack_propagate(False)

    result_icon_label = tk.Label(
        icon_frame,
        text=result_icon,
        font=("Arial", 34, "bold"),
        foreground="#FFFFFF",
        background=result_colour
    )

    result_icon_label.place(
        relx=0.5,
        rely=0.5,
        anchor="center"
    )

    # -----------------------------------------------------
    # RESULT HEADING
    # -----------------------------------------------------

    heading_label = tk.Label(
        content,
        text=result_heading,
        font=("Arial", 24, "bold"),
        foreground=result_colour,
        background=BACKGROUND_COLOUR
    )

    heading_label.pack()

    score_label = tk.Label(
        content,
        text=f"You scored {score} out of {total}",
        font=("Arial", 15, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    score_label.pack(
        pady=(8, 4)
    )

    result_label = tk.Label(
        content,
        text=f"Result: {result}",
        font=("Arial", 11, "bold"),
        foreground=result_colour,
        background=BACKGROUND_COLOUR
    )

    result_label.pack()

    percentage_label = tk.Label(
        content,
        text=f"{percentage}%",
        font=("Arial", 20, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR
    )

    percentage_label.pack(
        pady=(7, 4)
    )

    result_message_label = tk.Label(
        content,
        text=result_message,
        font=("Arial", 10),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        justify="center",
        wraplength=650
    )

    result_message_label.pack(
        pady=(0, 18)
    )

    # -----------------------------------------------------
    # FEEDBACK
    # -----------------------------------------------------

    feedback_frame = tk.Frame(
        content,
        background=result_background,
        highlightbackground=result_colour,
        highlightthickness=1
    )

    feedback_frame.pack(
        fill="x",
        pady=(0, 20)
    )

    feedback_heading = tk.Label(
        feedback_frame,
        text="Feedback",
        font=("Arial", 11, "bold"),
        foreground=result_colour,
        background=result_background
    )

    feedback_heading.pack(
        anchor="w",
        padx=18,
        pady=(13, 5)
    )

    if percentage == 100:
        feedback_text = (
            "Excellent work. You answered every question correctly and "
            "demonstrated a strong understanding of the course content."
        )

    elif passed:
        feedback_text = (
            "Good work. You passed the quiz and demonstrated a sound "
            "understanding of the course. Review any incorrect answers "
            "to strengthen your knowledge."
        )

    elif percentage >= 50:
        feedback_text = (
            "You are close to the required pass mark. Review the answers "
            "you missed and revisit the relevant lessons before trying again."
        )

    else:
        feedback_text = (
            "Some important areas need further review. Return to the module, "
            "read through each lesson again and then retake the quiz."
        )

    feedback_label = tk.Label(
        feedback_frame,
        text=feedback_text,
        font=("Arial", 10),
        foreground=TEXT_COLOUR,
        background=result_background,
        justify="left",
        anchor="w",
        wraplength=700
    )

    feedback_label.pack(
        fill="x",
        padx=18,
        pady=(0, 13)
    )

    def retake_quiz():
    """
    Retrieves the enrolment and starts another quiz attempt.
    """

    try:
        current_enrolment = get_user_course_enrolment(
            user.user_id,
            course_id
        )

        if current_enrolment is None:
            messagebox.showerror(
                "Quiz Error",
                "The course enrolment could not be found.",
                parent=root
            )
            return

        root.destroy()

        open_quiz_page(
            user,
            course_id,
            current_enrolment[0]
        )

    except Exception:
        messagebox.showerror(
            "Quiz Error",
            "The quiz could not be restarted.",
            parent=root
        )

    # -----------------------------------------------------
    # BUTTONS
    # -----------------------------------------------------

    button_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    button_frame.pack(
        fill="x"
    )

    review_button = tk.Button(
        button_frame,
        text="Review Answers",
        font=("Arial", 10, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR,
        activeforeground=DARK_PURPLE,
        activebackground=LIGHT_PURPLE,
        relief="solid",
        borderwidth=1,
        padx=18,
        pady=9,
        cursor="hand2"
    )

    review_button.pack(
        side="left"
    )

    if not passed:

    retake_button = tk.Button(
        button_frame,
        text="Retake Quiz",
        command=retake_quiz,
        font=("Arial", 10, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR,
        activeforeground=DARK_PURPLE,
        activebackground=LIGHT_PURPLE,
        relief="solid",
        borderwidth=1,
        padx=18,
        pady=9,
        cursor="hand2"
    )

    retake_button.pack(
        side="left",
        padx=(12, 0)
    )
    dashboard_button = tk.Button(
        button_frame,
        text="Back to Dashboard",
        command=lambda: return_to_dashboard(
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
        padx=20,
        pady=10,
        cursor="hand2"
    )

    dashboard_button.pack(
        side="right"
    )

    dashboard_button.bind(
        "<Enter>",
        lambda event: dashboard_button.config(
            background=BUTTON_HOVER_COLOUR
        )
    )

    dashboard_button.bind(
        "<Leave>",
        lambda event: dashboard_button.config(
            background=PRIMARY_PURPLE
        )
    )

    # -----------------------------------------------------
    # ANSWER REVIEW WINDOW
    # -----------------------------------------------------

    def open_answer_review():
        """
        Opens a separate window containing the submitted answers.
        """

        review_window = tk.Toplevel(root)

        review_window.title(
            "Lock IT Down - Review Answers"
        )

        review_window.geometry("760x600")
        review_window.minsize(650, 500)
        review_window.configure(
            background=BACKGROUND_COLOUR
        )

        review_heading = tk.Label(
            review_window,
            text="Review Answers",
            font=("Arial", 20, "bold"),
            foreground=DARK_PURPLE,
            background=BACKGROUND_COLOUR
        )

        review_heading.pack(
            anchor="w",
            padx=28,
            pady=(24, 4)
        )

        review_summary = tk.Label(
            review_window,
            text=(
                f"Score: {score}/{total}    "
                f"Result: {result}"
            ),
            font=("Arial", 10),
            foreground=SECONDARY_TEXT_COLOUR,
            background=BACKGROUND_COLOUR
        )

        review_summary.pack(
            anchor="w",
            padx=28,
            pady=(0, 16)
        )

        # A canvas and scrollbar allow long answer reviews to scroll
        review_canvas = tk.Canvas(
            review_window,
            background=BACKGROUND_COLOUR,
            highlightthickness=0
        )

        review_scrollbar = ttk.Scrollbar(
            review_window,
            orient="vertical",
            command=review_canvas.yview
        )

        review_content = tk.Frame(
            review_canvas,
            background=BACKGROUND_COLOUR
        )

        review_content.bind(
            "<Configure>",
            lambda event: review_canvas.configure(
                scrollregion=review_canvas.bbox("all")
            )
        )

        review_canvas.create_window(
            (0, 0),
            window=review_content,
            anchor="nw"
        )

        review_canvas.configure(
            yscrollcommand=review_scrollbar.set
        )

        review_canvas.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(28, 0),
            pady=(0, 20)
        )

        review_scrollbar.pack(
            side="right",
            fill="y",
            padx=(0, 20),
            pady=(0, 20)
        )

        if not answers:

            empty_label = tk.Label(
                review_content,
                text="No submitted answers are available.",
                font=("Arial", 10),
                foreground=SECONDARY_TEXT_COLOUR,
                background=BACKGROUND_COLOUR
            )

            empty_label.pack(
                pady=30
            )

        else:

            for answer_index, answer in enumerate(
                answers,
                start=1
            ):

                answer_correct = answer.get(
                    "correct",
                    False
                )

                if answer_correct:
                    answer_colour = "#067647"
                    answer_background = "#ECFDF3"
                    answer_status = "Correct"
                else:
                    answer_colour = "#B42318"
                    answer_background = "#FEF3F2"
                    answer_status = "Incorrect"

                answer_card = tk.Frame(
                    review_content,
                    background=answer_background,
                    highlightbackground=answer_colour,
                    highlightthickness=1
                )

                answer_card.pack(
                    fill="x",
                    pady=(0, 12)
                )

                question_label = tk.Label(
                    answer_card,
                    text=(
                        f"{answer_index}. "
                        f"{answer.get('question', '')}"
                    ),
                    font=("Arial", 10, "bold"),
                    foreground=TEXT_COLOUR,
                    background=answer_background,
                    justify="left",
                    anchor="w",
                    wraplength=620
                )

                question_label.pack(
                    fill="x",
                    padx=15,
                    pady=(12, 6)
                )

                submitted_answer_label = tk.Label(
                    answer_card,
                    text=(
                        "Your answer: "
                        f"{answer.get('selected_answer', '')}"
                    ),
                    font=("Arial", 9),
                    foreground=TEXT_COLOUR,
                    background=answer_background,
                    justify="left",
                    anchor="w",
                    wraplength=620
                )

                submitted_answer_label.pack(
                    fill="x",
                    padx=15,
                    pady=2
                )

                if not answer_correct:

                    correct_answer_label = tk.Label(
                        answer_card,
                        text=(
                            "Correct answer: "
                            f"{answer.get('correct_answer', '')}"
                        ),
                        font=("Arial", 9, "bold"),
                        foreground="#067647",
                        background=answer_background,
                        justify="left",
                        anchor="w",
                        wraplength=620
                    )

                    correct_answer_label.pack(
                        fill="x",
                        padx=15,
                        pady=2
                    )

                answer_status_label = tk.Label(
                    answer_card,
                    text=answer_status,
                    font=("Arial", 9, "bold"),
                    foreground=answer_colour,
                    background=answer_background
                )

                answer_status_label.pack(
                    anchor="w",
                    padx=15,
                    pady=(5, 12)
                )

        close_button = tk.Button(
            review_window,
            text="Close Review",
            command=review_window.destroy,
            font=("Arial", 10, "bold"),
            foreground="#FFFFFF",
            background=PRIMARY_PURPLE,
            activeforeground="#FFFFFF",
            activebackground=BUTTON_HOVER_COLOUR,
            relief="flat",
            borderwidth=0,
            padx=20,
            pady=8,
            cursor="hand2"
        )

        close_button.place(
            relx=0.95,
            rely=0.95,
            anchor="se"
        )

    review_button.config(
        command=open_answer_review
    )

    root.mainloop()

    from ui.employee import open_employee_page

    open_employee_page(user)

def open_quiz_page(user, course_id, enrolment_id):

    root = tk.Tk()

    root.title("Lock IT Down - Course Quiz")
    root.geometry("1100x700")
    root.minsize(950, 620)
    root.configure(background=BACKGROUND_COLOUR)

    # -----------------------------------------------------
    # VERIFY ENROLMENT AND LOAD QUESTIONS
    # -----------------------------------------------------

    try:
        enrolment = get_user_course_enrolment(
            user.user_id,
            course_id
        )

        questions = get_course_quiz_questions(
            course_id
        )

    except Exception:
        enrolment = None
        questions = []

        messagebox.showerror(
            "Quiz Error",
            "The quiz could not be loaded.",
            parent=root
        )

    if enrolment is None or enrolment[0] != enrolment_id:

        messagebox.showerror(
            "Access Denied",
            "You do not have access to this course quiz.",
            parent=root
        )

        root.destroy()
        open_my_training_page(user)
        return

    course_title = enrolment[3]
    due_date = enrolment[5]

    if not questions:

        messagebox.showinfo(
            "Quiz Unavailable",
            "No quiz questions have been added to this course yet.",
            parent=root
        )

        root.destroy()
        open_module_content_page(
            user,
            course_id
        )
        return

    # Store information that changes while the quiz is running
    quiz_state = {
        "current_question_index": 0,
        "score": 0,
        "answers": [],
        "submitted": False
    }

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
        lambda: return_to_dashboard(
            root,
            user
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  My Training",
        lambda: (
            root.destroy(),
            open_my_training_page(user)
        ),
        selected=True
    )

    create_sidebar_button(
        sidebar,
        "◦  Available Modules",
        lambda: (
            root.destroy(),
            open_available_modules_page(user)
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  My Progress",
        lambda: (
            root.destroy(),
            open_my_progress_page(user)
        )
    )

    create_sidebar_button(
        sidebar,
        "◦  Achievements",
        lambda: messagebox.showinfo(
            "Achievements",
            "The Achievements page will be connected separately.",
            parent=root
        )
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
        padx=45,
        pady=35
    )

    back_button = tk.Button(
        content,
        text="‹ Back to module",
        command=lambda: (
            root.destroy(),
            open_module_content_page(
                user,
                course_id
            )
        ),
        font=("Arial", 9),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR,
        activeforeground=DARK_PURPLE,
        activebackground=BACKGROUND_COLOUR,
        relief="flat",
        borderwidth=0,
        cursor="hand2"
    )

    back_button.pack(
        anchor="w",
        pady=(0, 15)
    )

    quiz_heading = tk.Label(
        content,
        text=f"{course_title} Quiz",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    quiz_heading.pack(
        anchor="w",
        pady=(0, 8)
    )

    question_number_label = tk.Label(
        content,
        text="",
        font=("Arial", 10, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR
    )

    question_number_label.pack(
        anchor="w",
        pady=(0, 8)
    )

    # -----------------------------------------------------
    # QUIZ PROGRESS
    # -----------------------------------------------------

    quiz_progress = ttk.Progressbar(
        content,
        orient="horizontal",
        mode="determinate",
        maximum=len(questions),
        value=1,
        style="Purple.Horizontal.TProgressbar"
    )

    quiz_progress.pack(
        fill="x",
        pady=(0, 25)
    )

    # -----------------------------------------------------
    # QUESTION CARD
    # -----------------------------------------------------

    question_card = tk.Frame(
        content,
        background=BACKGROUND_COLOUR,
        highlightbackground=BORDER_COLOUR,
        highlightthickness=1
    )

    question_card.pack(
        fill="both",
        expand=True
    )

    question_text_label = tk.Label(
        question_card,
        text="",
        font=("Arial", 14, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        justify="left",
        anchor="w",
        wraplength=700
    )

    question_text_label.pack(
        fill="x",
        padx=25,
        pady=(25, 20)
    )

    options_frame = tk.Frame(
        question_card,
        background=BACKGROUND_COLOUR
    )

    options_frame.pack(
        fill="both",
        expand=True,
        padx=25
    )

    selected_option_id = tk.IntVar(value=-1)

    option_buttons = []

    # -----------------------------------------------------
    # STATUS MESSAGE
    # -----------------------------------------------------

    status_label = tk.Label(
        content,
        text="",
        font=("Arial", 9),
        foreground="#B42318",
        background=BACKGROUND_COLOUR,
        justify="center"
    )

    status_label.pack(
        fill="x",
        pady=(12, 8)
    )

    # -----------------------------------------------------
    # SUBMIT BUTTON
    # -----------------------------------------------------

    submit_button = tk.Button(
        content,
        text="Submit Answer",
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        activeforeground="#FFFFFF",
        activebackground=BUTTON_HOVER_COLOUR,
        relief="flat",
        borderwidth=0,
        padx=24,
        pady=10,
        cursor="hand2"
    )

    submit_button.pack(
        anchor="e"
    )

    submit_button.bind(
        "<Enter>",
        lambda event: submit_button.config(
            background=BUTTON_HOVER_COLOUR
        )
    )

    submit_button.bind(
        "<Leave>",
        lambda event: submit_button.config(
            background=PRIMARY_PURPLE
        )
    )

    # -----------------------------------------------------
    # QUIZ LOGIC
    # -----------------------------------------------------

    def get_current_question():

        return questions[
            quiz_state["current_question_index"]
        ]

    def get_selected_option():

        selected_id = selected_option_id.get()

        for button_information in option_buttons:

            option = button_information["option"]

            if option.option_id == selected_id:
                return option

        return None

    def display_question():
        """
        Displays the current question and its answer options.
        """

        quiz_state["submitted"] = False
        selected_option_id.set(-1)
        status_label.config(text="")

        current_index = quiz_state["current_question_index"]
        current_question = get_current_question()

        question_number_label.config(
            text=(
                f"Question {current_index + 1} "
                f"of {len(questions)}"
            )
        )

        question_text_label.config(
            text=current_question.question_text
        )

        quiz_progress.config(
            value=current_index + 1
        )

        # Remove options from the previous question
        for widget in options_frame.winfo_children():
            widget.destroy()

        option_buttons.clear()

        try:
            options = get_question_options(
                current_question.question_id
            )

        except Exception:
            options = []

        if not options:

            status_label.config(
                text=(
                    "This question does not have any "
                    "answer options."
                )
            )

            submit_button.config(
                state="disabled"
            )

            return

        submit_button.config(
            state="normal",
            text="Submit Answer"
        )

        option_letters = [
            "A",
            "B",
            "C",
            "D",
            "E",
            "F"
        ]

        for option_index, option in enumerate(options):

            if option_index < len(option_letters):
                option_letter = option_letters[option_index]
            else:
                option_letter = str(option_index + 1)

            option_button = tk.Radiobutton(
                options_frame,
                text=(
                    f"{option_letter}    "
                    f"{option.option_text}"
                ),
                variable=selected_option_id,
                value=option.option_id,
                font=("Arial", 10),
                foreground=TEXT_COLOUR,
                background=BACKGROUND_COLOUR,
                activeforeground=DARK_PURPLE,
                activebackground=LIGHT_PURPLE,
                selectcolor=LIGHT_PURPLE,
                justify="left",
                anchor="w",
                wraplength=680,
                indicatoron=True,
                padx=12,
                pady=9,
                cursor="hand2"
            )

            option_button.pack(
                fill="x",
                pady=4
            )

            option_buttons.append({
                "button": option_button,
                "option": option
            })

    def finish_quiz():
        """
        Calculates and records the quiz result.
        """

        total_questions = len(questions)
        score = quiz_state["score"]

        percentage = round(
            (score / total_questions) * 100
        )

        if percentage >= QUIZ_PASS_MARK:
            result = "Passed"
            enrolment_status = "Completed"
            completed_at = date.today().isoformat()
            enrolment_progress = 100

        else:
            result = "Failed"
            enrolment_status = "In Progress"
            completed_at = None
            enrolment_progress = 100

        try:
            quiz_attempt_id = create_quiz_attempt(
                enrolment_id,
                score,
                total_questions,
                percentage,
                result,
                date.today().isoformat()
            )

            enrolment_updated = update_enrolment(
                enrolment_id,
                due_date,
                enrolment_status,
                enrolment_progress,
                completed_at
            )

            if not quiz_attempt_id or not enrolment_updated:
                raise RuntimeError(
                    "The quiz result could not be saved"
                )

        except Exception:

            messagebox.showerror(
                "Quiz Result Error",
                (
                    "Your quiz result could not be saved. "
                    "Please try again."
                ),
                parent=root
            )

            submit_button.config(
                state="normal",
                text="Submit Answer"
            )

            return

        root.destroy()

        open_quiz_result_page(
            user=user,
            course_id=course_id,
            score=score,
            total=total_questions,
            percentage=percentage,
            result=result,
            answers=quiz_state["answers"]
        )

    def get_correct_answer_text():
        for button_information in option_buttons:

            option = button_information["option"]

            if option.is_correct:
                return option.option_text

        return "No correct answer has been configured."
    
    def submit_answer():
        """
        Checks the selected answer and advances the quiz.
        """

        if quiz_state["submitted"]:
            return

        selected_option = get_selected_option()

        if selected_option is None:

            status_label.config(
                text=(
                    "Please select an answer before "
                    "continuing."
                )
            )

            return

        current_question = get_current_question()

        quiz_state["submitted"] = True

        try:
            answer_is_correct = current_question.check_answer(
                selected_option
            )

        except ValueError:
            status_label.config(
                text=(
                    "The selected answer does not belong "
                    "to this question."
                )
            )

            quiz_state["submitted"] = False
            return

        if answer_is_correct:
            quiz_state["score"] += 1

           quiz_state["answers"].append({
            "question": current_question.question_text,
            "selected_answer": selected_option.option_text,
            "correct_answer": get_correct_answer_text(),
            "correct": answer_is_correct
})

        # Disable the answer options to prevent the answer changing
        for button_information in option_buttons:

            button_information["button"].config(
                state="disabled"
            )

        if answer_is_correct:
            status_label.config(
                text="Correct answer.",
                foreground="#067647"
            )
        else:
            status_label.config(
                text="Incorrect answer.",
                foreground="#B42318"
            )

        if (
            quiz_state["current_question_index"]
            == len(questions) - 1
        ):
            submit_button.config(
                text="View Result"
            )
        else:
            submit_button.config(
                text="Next Question"
            )

        # Change the button action after checking the answer
        submit_button.config(
            command=continue_quiz
        )

    def continue_quiz():
        """
        Opens the next question or finishes the quiz.
        """

        if (
            quiz_state["current_question_index"]
            < len(questions) - 1
        ):

            quiz_state["current_question_index"] += 1
            submit_button.config(
                command=submit_answer
            )

            display_question()

        else:
            submit_button.config(
                state="disabled",
                text="Saving Result..."
            )

            root.update_idletasks()
            finish_quiz()

    submit_button.config(
        command=submit_answer
    )

    root.bind(
        "<Return>",
        lambda event: submit_button.invoke()
    )

    display_question()

    root.mainloop()
