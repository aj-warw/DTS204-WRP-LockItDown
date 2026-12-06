import tkinter as tk
from tkinter import messagebox
from pathlib import Path

from auth import authenticate_user, change_password, get_password_validation_message


BACKGROUND_COLOUR = "#FFFFFF"
PRIMARY_PURPLE = "#7A3FF2"
DARK_PURPLE = "#4D2397"
TEXT_COLOUR = "#1F1630"
SECONDARY_TEXT_COLOUR = "#6B6474"
ERROR_COLOUR = "#B42318"
BUTTON_HOVER_COLOUR = "#6930DB"


def load_logo(parent):
    project_folder = Path(__file__).resolve().parent.parent
    logo_path = project_folder / "assets" / "Logo.png"

    try:
        logo_image = tk.PhotoImage(file=str(logo_path))

        if logo_image.width() > 380:
            scale = max(1, logo_image.width() // 380)
            logo_image = logo_image.subsample(scale, scale)

        logo_label = tk.Label(
            parent,
            image=logo_image,
            background=BACKGROUND_COLOUR
        )
        logo_label.image = logo_image

    except tk.TclError:
        logo_label = tk.Label(
            parent,
            text="LOCK IT DOWN",
            font=("Arial", 25, "bold"),
            foreground=DARK_PURPLE,
            background=BACKGROUND_COLOUR
        )

    logo_label.pack(pady=(0, 15))


def create_entry(parent, show=None):
    return tk.Entry(
        parent,
        font=("Arial", 11),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        show=show,
        relief="solid",
        borderwidth=1
    )


def open_role_page(root, user):
    root.destroy()

    if user.role == "Admin":
        from ui.admin import open_admin_page
        open_admin_page(user)

    elif user.role == "Manager":
        from ui.manager import open_manager_page
        open_manager_page(user)

    elif user.role == "Employee":
        from ui.employee import open_employee_page
        open_employee_page(user)

    else:
        messagebox.showerror(
            "Access Denied",
            "The account does not have a recognised role"
        )


def open_welcome_page():
    root = tk.Tk()
    root.title("Lock IT Down")
    root.geometry("1000x650")
    root.configure(background=BACKGROUND_COLOUR)

    main_frame = tk.Frame(root, background=BACKGROUND_COLOUR)
    main_frame.place(relx=0.5, rely=0.47, anchor="center")

    load_logo(main_frame)

    subtitle = tk.Label(
        main_frame,
        text="Security Awareness Training Platform",
        font=("Arial", 13, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )
    subtitle.pack(pady=(0, 18))

    description = tk.Label(
        main_frame,
        text=(
            "Build practical cybersecurity knowledge through interactive "
            "training, quizzes and progress-based learning."
        ),
        font=("Arial", 11),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        wraplength=600
    )
    description.pack(pady=(0, 25))

    get_started_button = tk.Button(
        main_frame,
        text="Get Started",
        command=lambda: return_to_login(root),
        font=("Arial", 11, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        activebackground=BUTTON_HOVER_COLOUR,
        activeforeground="#FFFFFF",
        relief="flat",
        padx=25,
        pady=10
    )
    get_started_button.pack()

    root.mainloop()


def return_to_login(root):
    root.destroy()
    open_login_page()


def open_set_password_page(user, temporary_password):
    root = tk.Tk()
    root.title("Lock IT Down - Set Password")
    root.geometry("1000x650")
    root.configure(background=BACKGROUND_COLOUR)

    main_frame = tk.Frame(root, background=BACKGROUND_COLOUR, width=430)
    main_frame.place(relx=0.5, rely=0.47, anchor="center")

    heading = tk.Label(
        main_frame,
        text="Set Your Password",
        font=("Arial", 24, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )
    heading.pack(pady=(0, 20))

    new_password_label = tk.Label(
        main_frame,
        text="New Password",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )
    new_password_label.pack(anchor="w")

    new_password_entry = create_entry(main_frame, show="*")
    new_password_entry.pack(fill="x", ipady=8, pady=(5, 14))

    confirm_password_label = tk.Label(
        main_frame,
        text="Confirm Password",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )
    confirm_password_label.pack(anchor="w")

    confirm_password_entry = create_entry(main_frame, show="*")
    confirm_password_entry.pack(fill="x", ipady=8, pady=(5, 14))

    guidance = tk.Label(
        main_frame,
        text=(
            "Use at least 8 characters with an uppercase letter, "
            "lowercase letter, number and special character."
        ),
        font=("Arial", 9),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        wraplength=420
    )
    guidance.pack()

    status_label = tk.Label(
        main_frame,
        text="",
        font=("Arial", 9),
        foreground=ERROR_COLOUR,
        background=BACKGROUND_COLOUR
    )
    status_label.pack(pady=10)

    def submit_password():
        new_password = new_password_entry.get()
        confirmation = confirm_password_entry.get()
        validation_message = get_password_validation_message(new_password)

        if validation_message is not None:
            status_label.config(text=validation_message)
            return

        if new_password != confirmation:
            status_label.config(text="The passwords do not match")
            return

        updated = change_password(
            user.user_id,
            temporary_password,
            new_password
        )

        if not updated:
            status_label.config(text="The password could not be changed")
            return

        messagebox.showinfo(
            "Password Updated",
            "Your password was changed successfully",
            parent=root
        )
        open_role_page(root, user)

    set_password_button = tk.Button(
        main_frame,
        text="Set Password",
        command=submit_password,
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        relief="flat",
        pady=9
    )
    set_password_button.pack(fill="x")

    root.mainloop()


def open_forgotten_password_window(root):

    forgotten_window = tk.Toplevel(root)

    forgotten_window.title("Lock IT Down - Forgotten Password")

    forgotten_window.geometry("450x300")

    forgotten_window.resizable(False, False)

    forgotten_window.configure(
        background=BACKGROUND_COLOUR
    )

    heading = tk.Label(
        forgotten_window,
        text="Forgotten Password",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        pady=(30, 10)
    )

    instructions = tk.Label(
        forgotten_window,
        text=(
            "Enter your company email address below. "
            "If an account exists, an administrator will contact you."
        ),
        font=("Arial", 10),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        wraplength=360,
        justify="center"
    )

    instructions.pack(
        pady=(0, 15)
    )

    email_entry = create_entry(
        forgotten_window
    )

    email_entry.pack(
        fill="x",
        padx=45,
        ipady=8,
        pady=(0, 15)
    )

    def submit_request():

        email = email_entry.get().strip()

        if email == "":

            messagebox.showwarning(
                "Email Required",
                "Please enter your company email address.",
                parent=forgotten_window
            )

            return

        messagebox.showinfo(
            "Request Submitted",
            (
                "If an account exists for this email address, "
                "a password reset request will be sent to an administrator."
            ),
            parent=forgotten_window
        )

        forgotten_window.destroy()

    submit_button = tk.Button(
        forgotten_window,
        text="Submit Request",
        command=submit_request,
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        activeforeground="#FFFFFF",
        activebackground=BUTTON_HOVER_COLOUR,
        relief="flat",
        borderwidth=0,
        padx=20,
        pady=9,
        cursor="hand2"
    )

    submit_button.pack()

    email_entry.focus_set()


def open_login_page():
    root = tk.Tk()
    root.title("Lock IT Down - Login")
    root.geometry("1000x650")
    root.configure(background=BACKGROUND_COLOUR)

    main_frame = tk.Frame(root, background=BACKGROUND_COLOUR, width=420)
    main_frame.place(relx=0.5, rely=0.47, anchor="center")

    load_logo(main_frame)

    heading = tk.Label(
        main_frame,
        text="Welcome Back",
        font=("Arial", 24, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )
    heading.pack(pady=(0, 20))

    email_label = tk.Label(
        main_frame,
        text="Company Email",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )
    email_label.pack(anchor="w")

    email_entry = create_entry(main_frame)
    email_entry.pack(fill="x", ipady=8, pady=(5, 14))

    password_label = tk.Label(
        main_frame,
        text="Password",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )
    password_label.pack(anchor="w")

    password_entry = create_entry(main_frame, show="*")
    password_entry.pack(fill="x", ipady=8, pady=(5, 8))

    forgotten_password_button = tk.Button(
        main_frame,
        text="Forgotten password?",
        command=lambda: open_forgotten_password_window(root),
        font=("Arial", 9),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR,
        activeforeground=DARK_PURPLE,
        activebackground=BACKGROUND_COLOUR,
        relief="flat",
        borderwidth=0,
        cursor="hand2"
    )

    forgotten_password_button.pack(
        anchor="e",
        pady=(0, 5)
    )

    status_label = tk.Label(
        main_frame,
        text="",
        font=("Arial", 9),
        foreground=ERROR_COLOUR,
        background=BACKGROUND_COLOUR,
        wraplength=400
    )
    status_label.pack(pady=8)

    def attempt_login():
        email = email_entry.get().strip()
        password = password_entry.get()

        if email == "" or password == "":
            status_label.config(text="Please enter your email and password")
            return

        user = authenticate_user(email, password)

        if user is None:
            status_label.config(
                text="The email or password is incorrect, or the account is locked"
            )
            password_entry.delete(0, tk.END)
            return

        if user.must_change:
            root.destroy()
            open_set_password_page(user, password)
            return

        open_role_page(root, user)

    login_button = tk.Button(
        main_frame,
        text="Login",
        command=attempt_login,
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        relief="flat",
        pady=9
    )
    login_button.pack(fill="x")

    root.bind("<Return>", lambda event: attempt_login())
    email_entry.focus_set()
    root.mainloop()
