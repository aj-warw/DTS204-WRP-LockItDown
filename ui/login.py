import tkinter as tk
from tkinter import messagebox
from pathlib import Path

from auth import authenticate_user


# Colour palette taken from the Lock IT Down wireframes
BACKGROUND_COLOUR = "#FFFFFF"
PRIMARY_PURPLE = "#7A3FF2"
DARK_PURPLE = "#4D2397"
TEXT_COLOUR = "#1F1630"
SECONDARY_TEXT_COLOUR = "#6B6474"
PLACEHOLDER_COLOUR = "#9286A4"
ENTRY_BORDER_COLOUR = "#D8D1E2"
BUTTON_HOVER_COLOUR = "#6930DB"
ERROR_COLOUR = "#B42318"


def load_logo(parent):
    """
    Loads and displays the Lock IT Down logo.

    The logo should be stored as assets/Logo.png.
    A text version is shown if the image cannot be loaded.
    """
    project_folder = Path(__file__).resolve().parent.parent
    logo_path = project_folder / "assets" / "Logo.png"

    try:
        logo_image = tk.PhotoImage(file=str(logo_path))

        # Reduce the logo size if the original image is unusually large
        if logo_image.width() > 380:
            scale = max(1, logo_image.width() // 380)
            logo_image = logo_image.subsample(scale, scale)

        logo_label = tk.Label(
            parent,
            image=logo_image,
            background=BACKGROUND_COLOUR,
            borderwidth=0
        )

        # Keep a reference so Tkinter does not remove the image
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
    """
    Creates a consistently styled input field.
    """
    entry = tk.Entry(
        parent,
        font=("Arial", 11),
        foreground=TEXT_COLOUR,
        background="#FFFFFF",
        insertbackground=TEXT_COLOUR,
        relief="solid",
        borderwidth=1,
        highlightthickness=1,
        highlightbackground=ENTRY_BORDER_COLOUR,
        highlightcolor=PRIMARY_PURPLE,
        show=show
    )

    return entry


def clear_status(status_label):
    status_label.config(text="")


def set_status(status_label, message, is_error=True):
    """
    Displays validation and login messages inside the page.
    """
    status_label.config(
        text=message,
        foreground=ERROR_COLOUR if is_error else DARK_PURPLE
    )


def route_user_to_dashboard(user, root, status_label):
    """
    Sends the authenticated user to the correct page for their role.
    """
    if user.role == "Admin":
        from ui.admin import open_admin_page

        root.destroy()
        open_admin_page(user)

    elif user.role == "Manager":
        from ui.manager import open_manager_page

        root.destroy()
        open_manager_page(user)

    elif user.role == "Employee":
        from ui.employee import open_employee_page

        root.destroy()
        open_employee_page(user)

    else:
        set_status(
            status_label,
            "The account does not have a recognised role."
        )


def attempt_login(
    email_entry,
    password_entry,
    remember_variable,
    login_button,
    status_label,
    root
):
    """
    Validates the form, authenticates the user and opens the correct
    role-based page.
    """
    clear_status(status_label)

    email = email_entry.get().strip()
    password = password_entry.get()

    if email == "":
        set_status(
            status_label,
            "Please enter your company email address."
        )
        email_entry.focus_set()
        return

    if password == "":
        set_status(
            status_label,
            "Please enter your password."
        )
        password_entry.focus_set()
        return

    # Prevent repeated clicks while authentication is taking place
    login_button.config(
        state="disabled",
        text="Logging in..."
    )
    root.update_idletasks()

    try:
        user = authenticate_user(
            email,
            password
        )

        if user is None:
            set_status(
                status_label,
                (
                    "The email or password is incorrect, or the account "
                    "is inactive or locked."
                )
            )

            # Clear passwords after an unsuccessful attempt
            password_entry.delete(0, tk.END)
            password_entry.focus_set()
            return

        if user.must_change:
            messagebox.showwarning(
                "Password Change Required",
                (
                    "You must change your temporary password before "
                    "continuing."
                ),
                parent=root
            )

            # Page 3 will replace this temporary message with the
            # first-time password-change interface.
            set_status(
                status_label,
                "A new password must be set before access is granted.",
                is_error=False
            )
            return

        # The Remember me setting is held by the interface for now.
        # Passwords are never stored by this page.
        _remember_me = remember_variable.get()

        route_user_to_dashboard(
            user,
            root,
            status_label
        )

    except AttributeError as error:
        # Provides a clear development message if the User model does
        # not yet contain a method required by authentication.
        if "is_locked" in str(error):
            messagebox.showerror(
                "User Model Error",
                (
                    "The User model does not currently contain the "
                    "is_locked() method required by auth.py."
                ),
                parent=root
            )
        else:
            messagebox.showerror(
                "Login Error",
                "The login process could not be completed.",
                parent=root
            )

    except Exception:
        messagebox.showerror(
            "Login Error",
            (
                "An unexpected error occurred while logging in. "
                "Please try again."
            ),
            parent=root
        )

    finally:
        # This only runs while the login window still exists
        if root.winfo_exists():
            login_button.config(
                state="normal",
                text="Login"
            )


def forgot_password(status_label):
    """
    Temporary behaviour until a password recovery process is implemented.
    """
    set_status(
        status_label,
        (
            "Please contact an administrator to have your password reset."
        ),
        is_error=False
    )


def first_time_user(status_label):
    """
    Explains the current first-time login process.

    Administrators create accounts with temporary passwords. After the
    first successful login, the user will be required to set a new one.
    """
    set_status(
        status_label,
        (
            "First-time users should log in using the temporary password "
            "provided by an administrator."
        ),
        is_error=False
    )


def open_login_page():
    root = tk.Tk()

    root.title("Lock IT Down - Login")
    root.geometry("1000x650")
    root.minsize(800, 600)
    root.configure(background=BACKGROUND_COLOUR)

    # Main container keeps the form centred as the window is resized
    main_frame = tk.Frame(
        root,
        background=BACKGROUND_COLOUR,
        width=420
    )
    main_frame.place(
        relx=0.5,
        rely=0.48,
        anchor="center"
    )

    load_logo(main_frame)

    heading = tk.Label(
        main_frame,
        text="Welcome Back",
        font=("Arial", 24, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )
    heading.pack(pady=(0, 25))

    form_frame = tk.Frame(
        main_frame,
        background=BACKGROUND_COLOUR,
        width=400
    )
    form_frame.pack(fill="x")

    email_label = tk.Label(
        form_frame,
        text="Company Email",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        anchor="w"
    )
    email_label.pack(fill="x", pady=(0, 6))

    email_entry = create_entry(form_frame)
    email_entry.pack(
        fill="x",
        ipady=9,
        pady=(0, 16)
    )

    password_label = tk.Label(
        form_frame,
        text="Password",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        anchor="w"
    )
    password_label.pack(fill="x", pady=(0, 6))

    password_entry = create_entry(
        form_frame,
        show="*"
    )
    password_entry.pack(
        fill="x",
        ipady=9,
        pady=(0, 12)
    )

    options_frame = tk.Frame(
        form_frame,
        background=BACKGROUND_COLOUR
    )
    options_frame.pack(
        fill="x",
        pady=(0, 16)
    )

    remember_variable = tk.BooleanVar(value=False)

    remember_checkbox = tk.Checkbutton(
        options_frame,
        text="Remember me",
        variable=remember_variable,
        font=("Arial", 9),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        activebackground=BACKGROUND_COLOUR,
        activeforeground=TEXT_COLOUR,
        selectcolor=BACKGROUND_COLOUR,
        cursor="hand2",
        borderwidth=0,
        highlightthickness=0
    )
    remember_checkbox.pack(side="left")

    forgot_password_button = tk.Button(
        options_frame,
        text="Forgot password?",
        command=lambda: forgot_password(status_label),
        font=("Arial", 9),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR,
        activeforeground=DARK_PURPLE,
        activebackground=BACKGROUND_COLOUR,
        relief="flat",
        borderwidth=0,
        cursor="hand2"
    )
    forgot_password_button.pack(side="right")

    status_label = tk.Label(
        form_frame,
        text="",
        font=("Arial", 9),
        foreground=ERROR_COLOUR,
        background=BACKGROUND_COLOUR,
        justify="center",
        wraplength=390
    )
    status_label.pack(
        fill="x",
        pady=(0, 12)
    )

    login_button = tk.Button(
        form_frame,
        text="Login",
        font=("Arial", 11, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        activeforeground="#FFFFFF",
        activebackground=BUTTON_HOVER_COLOUR,
        cursor="hand2",
        relief="flat",
        borderwidth=0
    )
    login_button.pack(
        fill="x",
        ipady=10
    )

    login_button.config(
        command=lambda: attempt_login(
            email_entry,
            password_entry,
            remember_variable,
            login_button,
            status_label,
            root
        )
    )

    login_button.bind(
        "<Enter>",
        lambda event: login_button.config(
            background=BUTTON_HOVER_COLOUR
        )
    )

    login_button.bind(
        "<Leave>",
        lambda event: login_button.config(
            background=PRIMARY_PURPLE
        )
    )

    first_time_button = tk.Button(
        main_frame,
        text="First time user? Set your password",
        command=lambda: first_time_user(status_label),
        font=("Arial", 9),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR,
        activeforeground=DARK_PURPLE,
        activebackground=BACKGROUND_COLOUR,
        relief="flat",
        borderwidth=0,
        cursor="hand2"
    )
    first_time_button.pack(pady=(18, 0))

    # Pressing Enter submits the login form
    root.bind(
        "<Return>",
        lambda event: attempt_login(
            email_entry,
            password_entry,
            remember_variable,
            login_button,
            status_label,
            root
        )
    )

    email_entry.focus_set()

    root.mainloop()
