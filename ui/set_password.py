import tkinter as tk
from tkinter import messagebox

from auth import (
    change_password,
    get_password_validation_message
)

BACKGROUND_COLOUR = "#FFFFFF"
PRIMARY_PURPLE = "#7A3FF2"
DARK_PURPLE = "#4D2397"
TEXT_COLOUR = "#1F1630"
SECONDARY_TEXT_COLOUR = "#6B6474"
ENTRY_BORDER_COLOUR = "#D8D1E2"
BUTTON_HOVER_COLOUR = "#6930DB"
ERROR_COLOUR = "#B42318"
SUCCESS_COLOUR = "#067647"
GUIDANCE_BACKGROUND = "#F5F1FC"


def create_password_entry(parent):
    """
    Creates a consistently styled password entry field.
    """
    return tk.Entry(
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
        show="*"
    )


def set_status(status_label, message, is_error=True):
    """
    Displays validation or success messages underneath the form.
    """
    status_label.config(
        text=message,
        foreground=ERROR_COLOUR if is_error else SUCCESS_COLOUR
    )


def toggle_password_visibility(
    new_password_entry,
    confirm_password_entry,
    show_password_variable
):
    """
    Shows or hides both password fields.
    """
    if show_password_variable.get():
        new_password_entry.config(show="")
        confirm_password_entry.config(show="")
    else:
        new_password_entry.config(show="*")
        confirm_password_entry.config(show="*")


def route_user_to_dashboard(user, root):
    """
    Opens the correct dashboard after the password has been changed.
    """
    role = user.role.strip().title()

    root.destroy()

    if role == "Admin":
        from ui.admin import open_admin_page
        open_admin_page(user)

    elif role == "Manager":
        from ui.manager import open_manager_page
        open_manager_page(user)

    elif role == "Employee":
        from ui.employee import open_employee_page
        open_employee_page(user)

    else:
        messagebox.showerror(
            "Access Denied",
            "The account does not have a recognised role."
        )


def submit_new_password(
    user,
    temporary_password,
    new_password_entry,
    confirm_password_entry,
    set_password_button,
    status_label,
    root
):
    """
    Validates and securely changes a first-time user's password.
    """
    new_password = new_password_entry.get()
    confirm_password = confirm_password_entry.get()

    set_status(status_label, "")

    if new_password == "":
        set_status(
            status_label,
            "Please enter a new password."
        )
        new_password_entry.focus_set()
        return

    if confirm_password == "":
        set_status(
            status_label,
            "Please confirm your new password."
        )
        confirm_password_entry.focus_set()
        return

    validation_message = get_password_validation_message(
        new_password
    )

    if validation_message is not None:
        set_status(
            status_label,
            validation_message
        )
        new_password_entry.focus_set()
        return

    if new_password != confirm_password:
        set_status(
            status_label,
            "The passwords do not match."
        )
        confirm_password_entry.delete(0, tk.END)
        confirm_password_entry.focus_set()
        return

    if new_password == temporary_password:
        set_status(
            status_label,
            "Your new password cannot be the same as your temporary password."
        )
        new_password_entry.delete(0, tk.END)
        confirm_password_entry.delete(0, tk.END)
        new_password_entry.focus_set()
        return

    set_password_button.config(
        state="disabled",
        text="Updating Password..."
    )
    root.update_idletasks()

    try:
        updated = change_password(
            user.user_id,
            temporary_password,
            new_password
        )

        if not updated:
            set_status(
                status_label,
                (
                    "The password could not be changed. Check that the "
                    "password meets all requirements and try again."
                )
            )
            return

        # Remove the temporary and new passwords from the entry widgets
        new_password_entry.delete(0, tk.END)
        confirm_password_entry.delete(0, tk.END)

        set_status(
            status_label,
            "Your password has been changed successfully.",
            is_error=False
        )

        messagebox.showinfo(
            "Password Updated",
            (
                "Your password has been set successfully. "
                "You can now access the platform."
            ),
            parent=root
        )

        route_user_to_dashboard(
            user,
            root
        )

    except Exception:
        messagebox.showerror(
            "Password Change Error",
            (
                "An unexpected error occurred while updating your password. "
                "Please try again."
            ),
            parent=root
        )

    finally:
        if root.winfo_exists():
            set_password_button.config(
                state="normal",
                text="Set Password"
            )


def return_to_login(root):
    """
    Closes the password screen and returns to the login page.
    """
    from ui.login import open_login_page

    root.destroy()
    open_login_page()


def open_set_password_page(user, temporary_password):
    """
    Opens the first-time password setup page.

    The temporary password is passed directly from the successful login
    attempt. It is not written to a file or stored by the interface.
    """
    root = tk.Tk()

    root.title("Lock IT Down - Set Your Password")
    root.geometry("1000x650")
    root.minsize(800, 600)
    root.configure(background=BACKGROUND_COLOUR)

    main_frame = tk.Frame(
        root,
        background=BACKGROUND_COLOUR,
        width=430
    )
    main_frame.place(
        relx=0.5,
        rely=0.48,
        anchor="center"
    )

    # Circular-style user icon
    icon_frame = tk.Frame(
        main_frame,
        background=PRIMARY_PURPLE,
        width=78,
        height=78
    )
    icon_frame.pack(pady=(0, 18))
    icon_frame.pack_propagate(False)

    user_icon = tk.Label(
        icon_frame,
        text="\u263A",
        font=("Arial", 34),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE
    )
    user_icon.place(
        relx=0.5,
        rely=0.5,
        anchor="center"
    )

    heading = tk.Label(
        main_frame,
        text="Set Your Password",
        font=("Arial", 24, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )
    heading.pack(pady=(0, 8))

    introduction = tk.Label(
        main_frame,
        text=(
            f"Welcome, {user.name}. Create a secure password "
            "before continuing."
        ),
        font=("Arial", 10),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        justify="center",
        wraplength=420
    )
    introduction.pack(pady=(0, 22))

    form_frame = tk.Frame(
        main_frame,
        background=BACKGROUND_COLOUR,
        width=420
    )
    form_frame.pack(fill="x")

    new_password_label = tk.Label(
        form_frame,
        text="New Password",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        anchor="w"
    )
    new_password_label.pack(
        fill="x",
        pady=(0, 6)
    )

    new_password_entry = create_password_entry(form_frame)
    new_password_entry.pack(
        fill="x",
        ipady=9,
        pady=(0, 16)
    )

    confirm_password_label = tk.Label(
        form_frame,
        text="Confirm Password",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        anchor="w"
    )
    confirm_password_label.pack(
        fill="x",
        pady=(0, 6)
    )

    confirm_password_entry = create_password_entry(form_frame)
    confirm_password_entry.pack(
        fill="x",
        ipady=9,
        pady=(0, 10)
    )

    show_password_variable = tk.BooleanVar(value=False)

    show_password_checkbox = tk.Checkbutton(
        form_frame,
        text="Show passwords",
        variable=show_password_variable,
        command=lambda: toggle_password_visibility(
            new_password_entry,
            confirm_password_entry,
            show_password_variable
        ),
        font=("Arial", 9),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        activeforeground=TEXT_COLOUR,
        activebackground=BACKGROUND_COLOUR,
        selectcolor=BACKGROUND_COLOUR,
        borderwidth=0,
        highlightthickness=0,
        cursor="hand2"
    )
    show_password_checkbox.pack(
        anchor="w",
        pady=(0, 12)
    )

    guidance_frame = tk.Frame(
        form_frame,
        background=GUIDANCE_BACKGROUND,
        highlightbackground=ENTRY_BORDER_COLOUR,
        highlightthickness=1
    )
    guidance_frame.pack(
        fill="x",
        pady=(0, 12)
    )

    guidance_title = tk.Label(
        guidance_frame,
        text="Your password must contain:",
        font=("Arial", 9, "bold"),
        foreground=DARK_PURPLE,
        background=GUIDANCE_BACKGROUND,
        anchor="w"
    )
    guidance_title.pack(
        fill="x",
        padx=14,
        pady=(10, 4)
    )

    guidance_text = tk.Label(
        guidance_frame,
        text=(
            "\u2022 At least 8 characters\n"
            "\u2022 At least one uppercase letter\n"
            "\u2022 At least one lowercase letter\n"
            "\u2022 At least one number\n"
            "\u2022 At least one special character"
        ),
        font=("Arial", 9),
        foreground=SECONDARY_TEXT_COLOUR,
        background=GUIDANCE_BACKGROUND,
        justify="left",
        anchor="w"
    )
    guidance_text.pack(
        fill="x",
        padx=14,
        pady=(0, 10)
    )

    status_label = tk.Label(
        form_frame,
        text="",
        font=("Arial", 9),
        foreground=ERROR_COLOUR,
        background=BACKGROUND_COLOUR,
        justify="center",
        wraplength=410
    )
    status_label.pack(
        fill="x",
        pady=(0, 10)
    )

    set_password_button = tk.Button(
        form_frame,
        text="Set Password",
        font=("Arial", 11, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        activeforeground="#FFFFFF",
        activebackground=BUTTON_HOVER_COLOUR,
        relief="flat",
        borderwidth=0,
        cursor="hand2"
    )
    set_password_button.pack(
        fill="x",
        ipady=10
    )

    set_password_button.config(
        command=lambda: submit_new_password(
            user,
            temporary_password,
            new_password_entry,
            confirm_password_entry,
            set_password_button,
            status_label,
            root
        )
    )

    set_password_button.bind(
        "<Enter>",
        lambda event: set_password_button.config(
            background=BUTTON_HOVER_COLOUR
        )
    )

    set_password_button.bind(
        "<Leave>",
        lambda event: set_password_button.config(
            background=PRIMARY_PURPLE
        )
    )

    back_button = tk.Button(
        main_frame,
        text="\u2039 Back to Login",
        command=lambda: return_to_login(root),
        font=("Arial", 9),
        foreground=PRIMARY_PURPLE,
        background=BACKGROUND_COLOUR,
        activeforeground=DARK_PURPLE,
        activebackground=BACKGROUND_COLOUR,
        relief="flat",
        borderwidth=0,
        cursor="hand2"
    )
    back_button.pack(pady=(14, 0))

    root.bind(
        "<Return>",
        lambda event: submit_new_password(
            user,
            temporary_password,
            new_password_entry,
            confirm_password_entry,
            set_password_button,
            status_label,
            root
        )
    )

    new_password_entry.focus_set()

    root.mainloop()
