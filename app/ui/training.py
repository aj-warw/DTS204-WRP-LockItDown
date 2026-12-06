import tkinter as tk
from tkinter import messagebox, ttk
from datetime import date

from db import (
    get_all_courses,
    get_user_enrolments,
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
QUIZ_PASS_MARK = 70


# ---------------------------------------------------------
# NAVIGATION
# ---------------------------------------------------------

def return_to_dashboard(root, user):

    from ui.employee import open_employee_page

    root.destroy()

    open_employee_page(user)


def open_progress_page(root, user):

    from ui.employee import open_my_progress_page

    root.destroy()

    open_my_progress_page(user)


def open_achievements_page(root, user):

    from ui.employee import open_achievements_page

    root.destroy()

    open_achievements_page(user)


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


def create_training_sidebar(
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
        lambda: open_my_training(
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
        lambda: open_progress_page(
            root,
            user
        )
    )

    create_sidebar_button(
        sidebar,
        "◦ Achievements",
        lambda: open_achievements_page(
            root,
            user
        )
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


def open_my_training(root, user):

    root.destroy()

    open_my_training_page(user)


def open_available_modules(root, user):

    root.destroy()

    open_available_modules_page(user)


# ---------------------------------------------------------
# AVAILABLE MODULES
# ---------------------------------------------------------

def course_is_assigned(course_id, enrolments):

    for enrolment in enrolments:

        if enrolment[1] == course_id:

            return True

    return False


def open_course_details(root, course):

    messagebox.showinfo(
        course[1],
        (
            f"{course[2] or 'No description available.'}\n\n"
            f"Duration: {course[3]}\n"
            f"Reward: {course[4]} points"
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

    card = tk.Frame(
        parent,
        background=BACKGROUND_COLOUR,
        highlightbackground=BORDER_COLOUR,
        highlightthickness=1
    )

    title_label = tk.Label(
        card,
        text=course[1],
        font=("Arial", 13, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    title_label.pack(
        anchor="w",
        padx=18,
        pady=(17, 6)
    )

    description_label = tk.Label(
        card,
        text=course[2] or "No course description available.",
        font=("Arial", 9),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        justify="left",
        wraplength=310
    )

    description_label.pack(
        anchor="w",
        padx=18,
        pady=(0, 14)
    )

    information_label = tk.Label(
        card,
        text=f"Duration: {course[3]}        {course[4]} points",
        font=("Arial", 9),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    information_label.pack(
        anchor="w",
        padx=18,
        pady=(0, 14)
    )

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
        text="Open Module" if assigned else "View Module",
        command=(
            lambda: open_assigned_course(
                root,
                user,
                course[0]
            )
            if assigned
            else lambda: open_course_details(
                root,
                course
            )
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

    if assigned:

        view_button.config(
            command=lambda: open_assigned_course(
                root,
                user,
                course[0]
            )
        )

    else:

        view_button.config(
            command=lambda: open_course_details(
                root,
                course
            )
        )

    view_button.pack(
        side="right"
    )

    return card


def open_available_modules_page(user):

    root = tk.Tk()

    root.title("Lock IT Down - Available Training Modules")

    root.geometry("1100x700")

    root.minsize(950, 620)

    root.configure(
        background=BACKGROUND_COLOUR
    )

    create_training_sidebar(
        root,
        user,
        "Available Modules"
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
        text="Explore the cybersecurity training modules available on Lock IT Down.",
        font=("Arial", 10),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    subtitle.pack(
        anchor="w",
        pady=(5, 20)
    )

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

    course_container = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    course_container.pack(
        fill="both",
        expand=True
    )

    course_container.grid_columnconfigure(0, weight=1)
    course_container.grid_columnconfigure(1, weight=1)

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

            assigned = course_is_assigned(
                course[0],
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


# ---------------------------------------------------------
# MY TRAINING
# ---------------------------------------------------------

def format_training_date(due_date):

    if not due_date:

        return "No deadline"

    try:

        year, month, day = due_date.split("-")

        return f"{day}/{month}/{year}"

    except ValueError:

        return due_date


def get_status_colour(status):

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


def open_my_training_page(user):

    root = tk.Tk()

    root.title("Lock IT Down - My Training")

    root.geometry("1100x700")

    root.minsize(950, 620)

    root.configure(
        background=BACKGROUND_COLOUR
    )

    create_training_sidebar(
        root,
        user,
        "My Training"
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

    if not enrolments:

        empty_label = tk.Label(
            content,
            text="No training has been assigned to your account.",
            font=("Arial", 11),
            foreground=SECONDARY_TEXT_COLOUR,
            background=BACKGROUND_COLOUR
        )

        empty_label.pack(
            pady=70
        )

    else:

        for enrolment in enrolments:

            course_id = enrolment[1]
            course_title = enrolment[2]
            due_date = enrolment[3]
            status = enrolment[4]
            progress = enrolment[5]
            points_reward = enrolment[7]

            card = tk.Frame(
                content,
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
                background=BACKGROUND_COLOUR
            )

            title_label.pack(
                anchor="w"
            )

            details_label = tk.Label(
                left_section,
                text=(
                    f"Due: {format_training_date(due_date)}    "
                    f"{points_reward} points"
                ),
                font=("Arial", 9),
                foreground=SECONDARY_TEXT_COLOUR,
                background=BACKGROUND_COLOUR
            )

            details_label.pack(
                anchor="w",
                pady=(5, 10)
            )

            progress_bar = ttk.Progressbar(
                left_section,
                orient="horizontal",
                mode="determinate",
                maximum=100,
                value=progress
            )

            progress_bar.pack(
                fill="x"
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
                text=f"{status} - {progress}%",
                font=("Arial", 9, "bold"),
                foreground=get_status_colour(status),
                background=BACKGROUND_COLOUR
            )

            status_label.pack(
                pady=(0, 10)
            )

            if progress >= 100:

                button_text = "Review Course"

            elif progress > 0:

                button_text = "Continue"

            else:

                button_text = "Start Course"

            course_button = tk.Button(
                right_section,
                text=button_text,
                command=lambda selected_course_id=course_id: open_assigned_course(
                    root,
                    user,
                    selected_course_id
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

    root.mainloop()


# ---------------------------------------------------------
# TRAINING MODULE CONTENT
# ---------------------------------------------------------

def open_module_content_page(user, course_id):

    root = tk.Tk()

    root.title("Lock IT Down - Training Module")

    root.geometry("1100x700")

    root.minsize(950, 620)

    root.configure(
        background=BACKGROUND_COLOUR
    )

    try:

        enrolment = get_user_course_enrolment(
            user.user_id,
            course_id
        )

        lessons = get_course_lessons(
            course_id
        )

    except Exception:

        enrolment = None

        lessons = []

    if enrolment is None:

        messagebox.showerror(
            "Access Denied",
            "This course has not been assigned to your account.",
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

    current_lesson_index = 0

    for lesson_index, lesson in enumerate(lessons):

        if lesson[0] not in completed_lesson_ids:

            current_lesson_index = lesson_index

            break

    page_state = {
        "current_lesson_index": current_lesson_index,
        "completed_lesson_ids": completed_lesson_ids,
        "status": enrolment_status
    }

    create_training_sidebar(
        root,
        user,
        "My Training"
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

    back_button = tk.Button(
        content,
        text="‹ Back to modules",
        command=lambda: open_my_training(
            root,
            user
        ),
        font=("Arial", 9),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR,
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

    progress_bar = ttk.Progressbar(
        content,
        orient="horizontal",
        mode="determinate",
        maximum=100
    )

    progress_bar.pack(
        fill="x",
        pady=(0, 20)
    )

    lesson_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR,
        highlightbackground=BORDER_COLOUR,
        highlightthickness=1
    )

    lesson_frame.pack(
        fill="both",
        expand=True
    )

    challenge_label = tk.Label(
        lesson_frame,
        text="Security Challenge",
        font=("Arial", 16, "bold"),
        foreground=PRIMARY_PURPLE,
        background=LIGHT_PURPLE,
        width=20
    )

    challenge_label.pack(
        side="left",
        fill="y",
        padx=18,
        pady=18
    )

    lesson_content_label = tk.Label(
        lesson_frame,
        text="",
        font=("Arial", 11),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        justify="left",
        anchor="nw",
        wraplength=500
    )

    lesson_content_label.pack(
        side="left",
        fill="both",
        expand=True,
        padx=20,
        pady=20
    )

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
        relief="solid",
        borderwidth=1,
        padx=16,
        pady=8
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
        relief="flat",
        borderwidth=0,
        padx=18,
        pady=8
    )

    next_button.pack(
        side="right"
    )

    def calculate_progress():

        completed_lessons = len(
            page_state["completed_lesson_ids"]
        )

        return round(
            (completed_lessons / len(lessons)) * 100
        )

    def display_lesson():

        lesson_index = page_state["current_lesson_index"]

        lesson = lessons[lesson_index]

        lesson_heading.config(
            text=f"Lesson {lesson_index + 1}: {lesson[2]}"
        )

        lesson_content_label.config(
            text=lesson[3]
        )

        lesson_counter_label.config(
            text=f"{lesson_index + 1} / {len(lessons)}"
        )

        progress_bar.config(
            value=calculate_progress()
        )

        if lesson_index == 0:

            previous_button.config(
                state="disabled"
            )

        else:

            previous_button.config(
                state="normal"
            )

        if lesson_index == len(lessons) - 1:

            next_button.config(
                text="Finish Module ›"
            )

        else:

            next_button.config(
                text="Next ›"
            )

    def save_current_lesson():

        lesson = lessons[
            page_state["current_lesson_index"]
        ]

        lesson_id = lesson[0]

        if lesson_id not in page_state["completed_lesson_ids"]:

            create_lesson_progress(
                enrolment_id,
                lesson_id,
                date.today().isoformat()
            )

            page_state["completed_lesson_ids"].add(
                lesson_id
            )

        progress = calculate_progress()

        if page_state["status"].lower() not in (
            "complete",
            "completed"
        ):

            page_state["status"] = "In Progress"

        return update_enrolment(
            enrolment_id,
            due_date,
            page_state["status"],
            progress,
            completed_at
        )

    def move_to_next_lesson():

        try:

            saved = save_current_lesson()

        except Exception:

            saved = False

        if not saved:

            messagebox.showerror(
                "Progress Error",
                "The lesson progress could not be saved.",
                parent=root
            )

            return

        if page_state["current_lesson_index"] < len(lessons) - 1:

            page_state["current_lesson_index"] += 1

            display_lesson()

        else:

            start_quiz = messagebox.askyesno(
                "Module Complete",
                "Would you like to start the quiz now?",
                parent=root
            )

            if start_quiz:

                root.destroy()

                open_quiz_page(
                    user,
                    course_id,
                    enrolment_id
                )

    def move_to_previous_lesson():

        if page_state["current_lesson_index"] > 0:

            page_state["current_lesson_index"] -= 1

            display_lesson()

    previous_button.config(
        command=move_to_previous_lesson
    )

    next_button.config(
        command=move_to_next_lesson
    )

    display_lesson()

    root.mainloop()


# ---------------------------------------------------------
# QUIZ SCREEN
# ---------------------------------------------------------

def open_quiz_page(user, course_id, enrolment_id):

    root = tk.Tk()

    root.title("Lock IT Down - Course Quiz")

    root.geometry("1100x700")

    root.minsize(950, 620)

    root.configure(
        background=BACKGROUND_COLOUR
    )

    enrolment = get_user_course_enrolment(
        user.user_id,
        course_id
    )

    questions = get_course_quiz_questions(
        course_id
    )

    if enrolment is None or enrolment[0] != enrolment_id:

        messagebox.showerror(
            "Access Denied",
            "You do not have access to this quiz.",
            parent=root
        )

        root.destroy()

        open_my_training_page(user)

        return

    if not questions:

        messagebox.showinfo(
            "Quiz Unavailable",
            "No quiz questions have been added to this course.",
            parent=root
        )

        root.destroy()

        open_module_content_page(
            user,
            course_id
        )

        return

    course_title = enrolment[3]

    due_date = enrolment[5]

    quiz_state = {
        "question_index": 0,
        "score": 0,
        "answers": []
    }

    create_training_sidebar(
        root,
        user,
        "My Training"
    )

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

    heading = tk.Label(
        content,
        text=f"{course_title} Quiz",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 12)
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
        pady=(0, 5)
    )

    pass_mark_label = tk.Label(
        content,
        text=f"Pass mark: {QUIZ_PASS_MARK}%",
        font=("Arial", 9),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    pass_mark_label.pack(
        anchor="w",
        pady=(0, 15)
    )

    question_text_label = tk.Label(
        content,
        text="",
        font=("Arial", 14, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        justify="left",
        wraplength=700
    )

    question_text_label.pack(
        anchor="w",
        pady=(0, 20)
    )

    options_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    options_frame.pack(
        fill="both",
        expand=True
    )

    selected_option_id = tk.IntVar(
        value=-1
    )

    option_rows = []

    status_label = tk.Label(
        content,
        text="",
        font=("Arial", 9),
        foreground="#B42318",
        background=BACKGROUND_COLOUR
    )

    status_label.pack(
        pady=(10, 8)
    )

    submit_button = tk.Button(
        content,
        text="Submit Answer",
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        relief="flat",
        borderwidth=0,
        padx=24,
        pady=10
    )

    submit_button.pack(
        anchor="e"
    )

    def display_question():

        for widget in options_frame.winfo_children():

            widget.destroy()

        option_rows.clear()

        selected_option_id.set(-1)

        status_label.config(
            text=""
        )

        question_index = quiz_state["question_index"]

        question = questions[question_index]

        question_number_label.config(
            text=f"Question {question_index + 1} of {len(questions)}"
        )

        question_text_label.config(
            text=question.question_text
        )

        question_options = get_question_options(
            question.question_id
        )

        for option_index, option in enumerate(question_options):

            option_letter = chr(65 + option_index)

            option_button = tk.Radiobutton(
                options_frame,
                text=f"{option_letter}    {option.option_text}",
                variable=selected_option_id,
                value=option.option_id,
                font=("Arial", 10),
                foreground=TEXT_COLOUR,
                background=BACKGROUND_COLOUR,
                selectcolor=LIGHT_PURPLE,
                anchor="w",
                padx=12,
                pady=9
            )

            option_button.pack(
                fill="x",
                pady=4
            )

            option_rows.append(
                option
            )

        submit_button.config(
            text="Submit Answer",
            command=submit_answer
        )

    def submit_answer():

        selected_option = None

        for option in option_rows:

            if option.option_id == selected_option_id.get():

                selected_option = option

                break

        if selected_option is None:

            status_label.config(
                text="Please select an answer."
            )

            return

        question = questions[
            quiz_state["question_index"]
        ]

        answer_is_correct = question.check_answer(
            selected_option
        )

        correct_answer = ""

        for option in option_rows:

            if option.is_correct:

                correct_answer = option.option_text

        if answer_is_correct:

            quiz_state["score"] += 1

        quiz_state["answers"].append({
            "question": question.question_text,
            "selected_answer": selected_option.option_text,
            "correct_answer": correct_answer,
            "correct": answer_is_correct
        })

        if quiz_state["question_index"] < len(questions) - 1:

            quiz_state["question_index"] += 1

            display_question()

        else:

            finish_quiz()

    def finish_quiz():

        total = len(questions)

        score = quiz_state["score"]

        percentage = round(
            (score / total) * 100
        )

        if percentage >= QUIZ_PASS_MARK:

            result = "Passed"

            status = "Completed"

            completed_at = date.today().isoformat()

        else:

            result = "Failed"

            status = "In Progress"

            completed_at = None

        create_quiz_attempt(
            enrolment_id,
            score,
            total,
            percentage,
            result,
            date.today().isoformat()
        )

        update_enrolment(
            enrolment_id,
            due_date,
            status,
            100,
            completed_at
        )

        root.destroy()

        open_quiz_result_page(
            user,
            course_id,
            score,
            total,
            percentage,
            result,
            quiz_state["answers"]
        )

    submit_button.config(
        command=submit_answer
    )

    display_question()

    root.mainloop()


# ---------------------------------------------------------
# QUIZ RESULT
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

    root.geometry("1000x650")

    root.configure(
        background=BACKGROUND_COLOUR
    )

    content = tk.Frame(
        root,
        background=BACKGROUND_COLOUR
    )

    content.place(
        relx=0.5,
        rely=0.48,
        anchor="center"
    )

    passed = result == "Passed"

    result_colour = "#067647" if passed else "#B42318"

    result_heading = "Well Done!" if passed else "Keep Learning"

    heading = tk.Label(
        content,
        text=result_heading,
        font=("Arial", 25, "bold"),
        foreground=result_colour,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        pady=(0, 10)
    )

    score_label = tk.Label(
        content,
        text=f"You scored {score} out of {total}",
        font=("Arial", 15, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    score_label.pack(
        pady=5
    )

    result_label = tk.Label(
        content,
        text=f"Result: {result} ({percentage}%)",
        font=("Arial", 11, "bold"),
        foreground=result_colour,
        background=BACKGROUND_COLOUR
    )

    result_label.pack(
        pady=(0, 20)
    )

    button_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    button_frame.pack()

    def review_answers():

        review_window = tk.Toplevel(root)

        review_window.title("Review Answers")

        review_window.geometry("700x550")

        review_text = tk.Text(
            review_window,
            font=("Arial", 10),
            wrap="word"
        )

        review_text.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        for answer_index, answer in enumerate(answers, start=1):

            review_text.insert(
                "end",
                (
                    f"{answer_index}. {answer['question']}\n"
                    f"Your answer: {answer['selected_answer']}\n"
                    f"Correct answer: {answer['correct_answer']}\n\n"
                )
            )

        review_text.config(
            state="disabled"
        )

    review_button = tk.Button(
        button_frame,
        text="Review Answers",
        command=review_answers,
        font=("Arial", 10, "bold"),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR,
        relief="solid",
        borderwidth=1,
        padx=18,
        pady=9
    )

    review_button.pack(
        side="left",
        padx=6
    )

    if not passed:

        enrolment = get_user_course_enrolment(
            user.user_id,
            course_id
        )

        retake_button = tk.Button(
            button_frame,
            text="Retake Quiz",
            command=lambda: (
                root.destroy(),
                open_quiz_page(
                    user,
                    course_id,
                    enrolment[0]
                )
            ),
            font=("Arial", 10, "bold"),
            foreground=PRIMARY_PURPLE,
            background=BACKGROUND_COLOUR,
            relief="solid",
            borderwidth=1,
            padx=18,
            pady=9
        )

        retake_button.pack(
            side="left",
            padx=6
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
        relief="flat",
        borderwidth=0,
        padx=20,
        pady=10
    )

    dashboard_button.pack(
        side="left",
        padx=6
    )

    root.mainloop()
