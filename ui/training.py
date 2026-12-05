import tkinter as tk
from tkinter import ttk, messagebox

from db import (
    get_all_courses,
    get_user_enrolments,
    get_course_lessons,
    complete_assigned_lesson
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

def open_assigned_course(root, user, course_id, on_progress_change=None):
    # Load the course, its lessons and the employee's enrolments
    try:
        course = next(
            (item for item in get_all_courses() if item[0] == course_id),
            None
        )

        enrolments = get_user_enrolments(user.user_id)
        lessons = get_course_lessons(course_id)

    except Exception as error:
        print(f"Could not load course: {error}")
        messagebox.showerror(
            "Course Error",
            "The selected course could not be loaded.",
            parent=root
        )
        return

    if course is None:
        messagebox.showerror(
            "Course Error",
            "Course not found.",
            parent=root
        )
        return

    # Only assigned employees can access this training course
    if not any(enrolment[1] == course_id for enrolment in enrolments):
        messagebox.showwarning(
            "Access Denied",
            "This course has not been assigned to you.",
            parent=root
        )
        return

    if not lessons:
        messagebox.showinfo(
            "No Lessons",
            "This course does not have any lessons yet.",
            parent=root
        )
        return

    # Open a separate window for the course
    window = tk.Toplevel(root)
    window.title(f"Lock IT Down - {course[1]}")
    window.geometry("900x600")
    window.minsize(750, 450)
    window.configure(background=BACKGROUND_COLOUR)

    heading = tk.Label(
        window,
        text=course[1],
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )
    heading.pack(anchor="w", padx=24, pady=(22, 14))

    body = tk.Frame(window, background=BACKGROUND_COLOUR)
    body.pack(fill="both", expand=True, padx=24, pady=(0, 20))

    # Left side: lesson selection
    sidebar = tk.Frame(body, background=BACKGROUND_COLOUR)
    sidebar.pack(side="left", fill="y", padx=(0, 18))

    tk.Label(
        sidebar,
        text="Lessons",
        font=("Arial", 11, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    ).pack(anchor="w", pady=(0, 8))

    lesson_list = tk.Listbox(
        sidebar,
        width=31,
        font=("Arial", 10),
        selectbackground=PRIMARY_PURPLE,
        selectforeground="#FFFFFF",
        exportselection=False
    )
    lesson_list.pack(fill="y", expand=True)

    # Right side: lesson content
    content_frame = tk.Frame(body, background=BACKGROUND_COLOUR)
    content_frame.pack(side="left", fill="both", expand=True)

    lesson_title = tk.Label(
        content_frame,
        font=("Arial", 14, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR,
        wraplength=460,
        justify="left"
    )
    lesson_title.pack(anchor="w", pady=(0, 10))

    lesson_text = tk.Text(
        content_frame,
        wrap="word",
        height=8,
        font=("Arial", 11),
        background=BACKGROUND_COLOUR,
        foreground=TEXT_COLOUR,
        padx=14,
        pady=12,
        relief="solid",
        borderwidth=1
    )
    lesson_text.pack(fill="both", expand=True)

    # Display the selected lesson
    def show_selected_lesson(event=None):
        selection = lesson_list.curselection()

        if not selection:
            return

        lesson = lessons[selection[0]]

        lesson_title.config(text=lesson[1])

        lesson_text.config(state="normal")
        lesson_text.delete("1.0", tk.END)
        lesson_text.insert(
            "1.0",
            lesson[2] or "No lesson content available."
        )
        lesson_text.config(state="disabled")

    # Populate the lesson list
    for lesson in lessons:
        lesson_list.insert(
            tk.END,
            f"{lesson[3]}. {lesson[1]}"
        )

    lesson_list.bind(
        "<<ListboxSelect>>",
        show_selected_lesson
    )

    # Display the first lesson automatically
    lesson_list.selection_set(0)
    show_selected_lesson()

    # Display the current course progress
    progress_label = tk.Label(
        window,
        text="",
        font=("Arial", 10, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )
    progress_label.pack(pady=(0, 8))

    def mark_selected_complete():
        selection = lesson_list.curselection()

        if not selection:
            messagebox.showwarning(
                "No Lesson Selected",
                "Please select a lesson before marking it complete.",
                parent=window
            )
            return

        lesson_id = lessons[selection[0]][0]

        try:

            result = complete_assigned_lesson(
                user.user_id,
                course_id,
                lesson_id
            )

        except Exception as error:
            print(f"Lesson completion error: {error}")
            messagebox.showerror(
                "Completion Error",
                "Could not save lesson progress.",
                parent=window
            )
            return

        progress_label.config(
            text=f"Course progress: {result['progress']}%"
        )

        if on_progress_change is not None:
            on_progress_change(result)

        if result["already_completed"]:
            messagebox.showinfo(
                "Already Completed",
                "You've already completed this lesson.",
                parent=window
            )
        else:
            messagebox.showinfo(
                "Lesson Completed",
                "Your progress has been saved.",
                parent=window
            )

    complete_button = tk.Button(
        window,
        text="Mark Lesson as Complete",
        command=mark_selected_complete,
        font=("Arial", 11, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        padx=20,
        pady=10,
        cursor="hand2"
    )
    complete_button.pack(pady=(0, 20))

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
                command=None,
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

            # Update this course card after a lesson is completed
            def refresh_card(
                result,
                bar=progress_bar,
                percentage=progress_label,
                state=status_label,
                button=course_button
            ):
                value = result["progress"]

                bar.config(value=value)

                percentage.config(
                    text=f"{value}%"
                )

                state.config(
                    text=result["status"],
                    foreground=get_status_colour(result["status"])
                )

                if value >= 100:
                    button.config(text="Review Course")
                elif value > 0:
                    button.config(text="Continue")
                else:
                    button.config(text="Start Course")

            course_button.config(
                command=lambda selected_course_id=course_id,
                               callback=refresh_card: open_assigned_course(
                    root,
                    user,
                    selected_course_id,
                    callback
                )
            )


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


