import tkinter as tk
from tkinter import messagebox, ttk

from auth import (
    register_user,
    disable_user_account,
    administrator_unlock_account,
    administrator_reset_password,
    administrator_reactivate_account,
    administrator_update_user
)

from db import (
    all_users,
    users_by_role,
    update_manager,
    system_counts,
    audit_logs,
    get_user_account_details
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


def change_page(root, page, user):

    root.destroy()

    page(user)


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


def create_admin_sidebar(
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
        text="ADMIN",
        font=("Arial", 11, "bold"),
        foreground=DARK_PURPLE,
        background=SIDEBAR_COLOUR
    )

    role_label.pack(
        anchor="w",
        padx=22,
        pady=(25, 15)
    )

    pages = [
        ("Dashboard", open_admin_page),
        ("Manage Users", open_manage_users_page),
        ("Create User", open_create_user_page),
        ("Link Manager", open_link_manager_page),
        ("System Data", open_system_data_page)
    ]

    for page_name, page_function in pages:

        create_sidebar_button(
            sidebar,
            page_name,
            lambda selected_function=page_function: change_page(
                root,
                selected_function,
                user
            ),
            selected=selected_page == page_name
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


def create_page(user, title, selected_page):

    root = tk.Tk()

    root.title(f"Lock IT Down - {title}")

    root.geometry("1100x700")

    root.minsize(950, 620)

    root.configure(
        background=BACKGROUND_COLOUR
    )

    create_admin_sidebar(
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


def create_action_card(
    parent,
    title,
    command,
    row,
    column
):

    card = tk.Frame(
        parent,
        background=BACKGROUND_COLOUR,
        highlightbackground=BORDER_COLOUR,
        highlightthickness=1
    )

    card.grid(
        row=row,
        column=column,
        sticky="nsew",
        padx=10,
        pady=10
    )

    title_label = tk.Label(
        card,
        text=title,
        font=("Arial", 14, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    title_label.pack(
        expand=True,
        pady=(35, 20)
    )

    open_button = tk.Button(
        card,
        text="Open",
        command=command,
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        relief="flat",
        borderwidth=0,
        padx=20,
        pady=9
    )

    open_button.pack(
        pady=(0, 30)
    )


def open_admin_page(user):

    root, content = create_page(
        user,
        "Admin Dashboard",
        "Dashboard"
    )

    heading = tk.Label(
        content,
        text="Admin Dashboard",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 20)
    )

    action_grid = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    action_grid.pack(
        fill="both",
        expand=True
    )

    action_grid.grid_columnconfigure(0, weight=1)
    action_grid.grid_columnconfigure(1, weight=1)
    action_grid.grid_rowconfigure(0, weight=1)
    action_grid.grid_rowconfigure(1, weight=1)

    create_action_card(
        action_grid,
        "Create User Account",
        lambda: change_page(
            root,
            open_create_user_page,
            user
        ),
        0,
        0
    )

    create_action_card(
        action_grid,
        "Manage Users",
        lambda: change_page(
            root,
            open_manage_users_page,
            user
        ),
        0,
        1
    )

    create_action_card(
        action_grid,
        "Link Employee to Manager",
        lambda: change_page(
            root,
            open_link_manager_page,
            user
        ),
        1,
        0
    )

    create_action_card(
        action_grid,
        "View System Data",
        lambda: change_page(
            root,
            open_system_data_page,
            user
        ),
        1,
        1
    )

    root.mainloop()


def open_create_user_page(user):

    root, content = create_page(
        user,
        "Create User",
        "Create User"
    )

    heading = tk.Label(
        content,
        text="Create User Account",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 20)
    )

    name_label = tk.Label(
        content,
        text="Full Name",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    name_label.pack(
        anchor="w"
    )

    name_entry = tk.Entry(
        content,
        font=("Arial", 11)
    )

    name_entry.pack(
        fill="x",
        ipady=8,
        pady=(5, 15)
    )

    email_label = tk.Label(
        content,
        text="Email",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    email_label.pack(
        anchor="w"
    )

    email_entry = tk.Entry(
        content,
        font=("Arial", 11)
    )

    email_entry.pack(
        fill="x",
        ipady=8,
        pady=(5, 15)
    )

    role_label = tk.Label(
        content,
        text="Role",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    role_label.pack(
        anchor="w"
    )

    role_box = ttk.Combobox(
        content,
        values=(
            "Employee",
            "Manager",
            "Admin"
        ),
        state="readonly"
    )

    role_box.pack(
        fill="x",
        pady=(5, 15)
    )

    managers = users_by_role(
        "Manager"
    )

    manager_values = [""]

    for manager in managers:

        manager_values.append(
            f"{manager['name']} ({manager['email']})"
        )

    manager_label = tk.Label(
        content,
        text="Manager (Employees only)",
        font=("Arial", 10, "bold"),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )

    manager_label.pack(
        anchor="w"
    )

    manager_box = ttk.Combobox(
        content,
        values=manager_values,
        state="readonly"
    )

    manager_box.pack(
        fill="x",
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

    def create_account():

        manager_id = None

        if manager_box.current() > 0:

            manager_id = managers[
                manager_box.current() - 1
            ]["user_id"]

        result = register_user(
            name_entry.get().strip(),
            email_entry.get().strip(),
            role_box.get(),
            manager_id
        )

        if result is None:

            status_label.config(
                text="The account could not be created. Check the fields and email address."
            )

            return

        user_id, temporary_password = result

        status_label.config(
            text=f"Account created. Temporary password: {temporary_password}",
            foreground="#067647"
        )

    create_button = tk.Button(
        content,
        text="Create User",
        command=create_account,
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        relief="flat",
        borderwidth=0,
        padx=20,
        pady=10
    )

    create_button.pack(
        anchor="e"
    )

    root.mainloop()


def open_manage_users_page(user):

    root, content = create_page(
        user,
        "Manage Users",
        "Manage Users"
    )

    heading = tk.Label(
        content,
        text="Manage Users",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 15)
    )

    search_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    search_frame.pack(
        fill="x",
        pady=(0, 15)
    )

    search_entry = tk.Entry(
        search_frame,
        font=("Arial", 11)
    )

    search_entry.pack(
        side="left",
        fill="x",
        expand=True,
        ipady=8,
        padx=(0, 10)
    )

    filter_box = ttk.Combobox(
        search_frame,
        values=(
            "All Users",
            "Employees",
            "Managers",
            "Administrators",
            "Active",
            "Inactive",
            "Locked"
        ),
        state="readonly",
        width=18
    )

    filter_box.set("All Users")

    filter_box.pack(
        side="right"
    )

    columns = (
        "name",
        "email",
        "role",
        "manager",
        "active",
        "locked"
    )

    user_table = ttk.Treeview(
        content,
        columns=columns,
        show="headings"
    )

    for column, title in (
        ("name", "Name"),
        ("email", "Email"),
        ("role", "Role"),
        ("manager", "Manager"),
        ("active", "Active"),
        ("locked", "Locked")
    ):

        user_table.heading(
            column,
            text=title
        )

    user_table.pack(
        fill="both",
        expand=True
    )

    def account_matches_filter(account):

        selected_filter = filter_box.get()

        if selected_filter == "Employees":

            return account["role"] == "Employee"

        if selected_filter == "Managers":

            return account["role"] == "Manager"

        if selected_filter == "Administrators":

            return account["role"] == "Admin"

        if selected_filter == "Active":

            return bool(account["active"])

        if selected_filter == "Inactive":

            return not bool(account["active"])

        if selected_filter == "Locked":

            return bool(account["account_locked"])

        return True

    def load_users():

        for item in user_table.get_children():

            user_table.delete(item)

        accounts = all_users(
            search_entry.get().strip()
        )

        for account in accounts:

            if not account_matches_filter(account):

                continue

            user_table.insert(
                "",
                "end",
                iid=str(account["user_id"]),
                values=(
                    account["name"],
                    account["email"],
                    account["role"],
                    account["manager_name"] or "-",
                    "Yes" if account["active"] else "No",
                    "Yes" if account["account_locked"] else "No"
                )
            )

    def get_selected_user_id():

        selected = user_table.selection()

        if not selected:

            messagebox.showwarning(
                "Select User",
                "Select a user first.",
                parent=root
            )

            return None

        return int(selected[0])

    def reset_selected_password():

        user_id = get_selected_user_id()

        if user_id is None:

            return

        confirmed = messagebox.askyesno(
            "Reset Password",
            (
                "Reset the selected user's password?\n\n"
                "Their current password will stop working immediately."
            ),
            parent=root
        )

        if not confirmed:

            return

        temporary_password = administrator_reset_password(
            user,
            user_id
        )

        if temporary_password is None:

            messagebox.showerror(
                "Reset Failed",
                "The password could not be reset.",
                parent=root
            )

            return

        messagebox.showinfo(
            "Temporary Password",
            (
                "The password was reset successfully.\n\n"
                f"Temporary password: {temporary_password}\n\n"
                "Copy this password now. The user must change it when they next log in."
            ),
            parent=root
        )

        load_users()

    def deactivate_selected_user():

        user_id = get_selected_user_id()

        if user_id is None:

            return

        if messagebox.askyesno(
            "Deactivate Account",
            "Deactivate the selected account?",
            parent=root
        ):

            disable_user_account(user_id)

            load_users()

    def reactivate_selected_user():

        user_id = get_selected_user_id()

        if user_id is None:

            return

        if messagebox.askyesno(
            "Reactivate Account",
            "Reactivate the selected account?",
            parent=root
        ):

            administrator_reactivate_account(
                user,
                user_id
            )

            load_users()

    def unlock_selected_user():

        user_id = get_selected_user_id()

        if user_id is None:

            return

        if messagebox.askyesno(
            "Unlock Account",
            "Unlock the selected account and clear failed login attempts?",
            parent=root
        ):

            administrator_unlock_account(
                user,
                user_id
            )

            load_users()

    def edit_selected_user():

        user_id = get_selected_user_id()

        if user_id is None:

            return

        account = get_user_account_details(
            user_id
        )

        if account is None:

            return

        edit_window = tk.Toplevel(root)

        edit_window.title("Edit User")

        edit_window.geometry("500x470")

        edit_window.configure(
            background=BACKGROUND_COLOUR
        )

        fields = {}

        for label, key in (
            ("Full Name", "name"),
            ("Email", "email")
        ):

            tk.Label(
                edit_window,
                text=label,
                font=("Arial", 10, "bold"),
                foreground=SECONDARY_TEXT_COLOUR,
                background=BACKGROUND_COLOUR
            ).pack(
                anchor="w",
                padx=30,
                pady=(18, 5)
            )

            entry = tk.Entry(
                edit_window,
                font=("Arial", 11)
            )

            entry.insert(
                0,
                account[key]
            )

            entry.pack(
                fill="x",
                padx=30,
                ipady=7
            )

            fields[key] = entry

        tk.Label(
            edit_window,
            text="Role",
            font=("Arial", 10, "bold"),
            foreground=SECONDARY_TEXT_COLOUR,
            background=BACKGROUND_COLOUR
        ).pack(
            anchor="w",
            padx=30,
            pady=(18, 5)
        )

        role_box = ttk.Combobox(
            edit_window,
            values=("Employee", "Manager", "Admin"),
            state="readonly"
        )

        role_box.set(
            account["role"]
        )

        role_box.pack(
            fill="x",
            padx=30
        )

        managers = users_by_role(
            "Manager"
        )

        manager_values = ["No Manager"]

        for manager in managers:

            manager_values.append(
                f"{manager['name']} ({manager['email']})"
            )

        tk.Label(
            edit_window,
            text="Manager",
            font=("Arial", 10, "bold"),
            foreground=SECONDARY_TEXT_COLOUR,
            background=BACKGROUND_COLOUR
        ).pack(
            anchor="w",
            padx=30,
            pady=(18, 5)
        )

        manager_box = ttk.Combobox(
            edit_window,
            values=manager_values,
            state="readonly"
        )

        manager_box.current(0)

        for index, manager in enumerate(managers, start=1):

            if manager["user_id"] == account["manager_id"]:

                manager_box.current(index)

        manager_box.pack(
            fill="x",
            padx=30
        )

        def save_changes():

            manager_id = None

            if role_box.get() == "Employee" and manager_box.current() > 0:

                manager_id = managers[
                    manager_box.current() - 1
                ]["user_id"]

            saved = administrator_update_user(
                user,
                user_id,
                fields["name"].get(),
                fields["email"].get(),
                role_box.get(),
                manager_id
            )

            if not saved:

                messagebox.showerror(
                    "Update Failed",
                    "Check the details and make sure the email address is unique.",
                    parent=edit_window
                )

                return

            messagebox.showinfo(
                "User Updated",
                "The user details were updated successfully.",
                parent=edit_window
            )

            edit_window.destroy()

            load_users()

        tk.Button(
            edit_window,
            text="Save User",
            command=save_changes,
            font=("Arial", 10, "bold"),
            foreground="#FFFFFF",
            background=PRIMARY_PURPLE,
            relief="flat",
            padx=20,
            pady=9
        ).pack(
            pady=25
        )

    search_entry.bind(
        "<KeyRelease>",
        lambda event: load_users()
    )

    filter_box.bind(
        "<<ComboboxSelected>>",
        lambda event: load_users()
    )

    button_frame = tk.Frame(
        content,
        background=BACKGROUND_COLOUR
    )

    button_frame.pack(
        fill="x",
        pady=(10, 0)
    )

    buttons = (
        ("Edit User", edit_selected_user),
        ("Reset Password", reset_selected_password),
        ("Unlock", unlock_selected_user),
        ("Deactivate", deactivate_selected_user),
        ("Reactivate", reactivate_selected_user)
    )

    for button_text, button_command in buttons:

        tk.Button(
            button_frame,
            text=button_text,
            command=button_command,
            font=("Arial", 9, "bold"),
            foreground=PRIMARY_PURPLE,
            background=BACKGROUND_COLOUR,
            relief="solid",
            borderwidth=1,
            padx=12,
            pady=7
        ).pack(
            side="left",
            padx=(0, 8)
        )

    load_users()

    root.mainloop()


def open_link_manager_page(user):

    root, content = create_page(
        user,
        "Link Manager",
        "Link Manager"
    )

    heading = tk.Label(
        content,
        text="Link Employee to Manager",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 20)
    )

    employees = users_by_role(
        "Employee"
    )

    managers = users_by_role(
        "Manager"
    )

    employee_values = []

    for employee in employees:

        employee_values.append(
            f"{employee['name']} ({employee['email']})"
        )

    manager_values = []

    for manager in managers:

        manager_values.append(
            f"{manager['name']} ({manager['email']})"
        )

    employee_box = ttk.Combobox(
        content,
        values=employee_values,
        state="readonly"
    )

    employee_box.pack(
        fill="x",
        pady=(0, 15)
    )

    manager_box = ttk.Combobox(
        content,
        values=manager_values,
        state="readonly"
    )

    manager_box.pack(
        fill="x",
        pady=(0, 15)
    )

    status_label = tk.Label(
        content,
        text="",
        foreground="#B42318",
        background=BACKGROUND_COLOUR
    )

    status_label.pack(
        pady=10
    )

    def save_link():

        if employee_box.current() == -1 or manager_box.current() == -1:

            status_label.config(
                text="Select an employee and manager."
            )

            return

        employee_id = employees[
            employee_box.current()
        ]["user_id"]

        manager_id = managers[
            manager_box.current()
        ]["user_id"]

        update_manager(
            employee_id,
            manager_id
        )

        status_label.config(
            text="The employee was linked to the manager.",
            foreground="#067647"
        )

    save_button = tk.Button(
        content,
        text="Save Link",
        command=save_link,
        font=("Arial", 10, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        relief="flat",
        borderwidth=0,
        padx=20,
        pady=10
    )

    save_button.pack(
        anchor="e"
    )

    root.mainloop()


def open_system_data_page(user):

    root, content = create_page(
        user,
        "System Data",
        "System Data"
    )

    heading = tk.Label(
        content,
        text="System Data",
        font=("Arial", 20, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )

    heading.pack(
        anchor="w",
        pady=(0, 20)
    )

    counts = system_counts()

    count_text = ""

    for table_name, total in counts.items():

        count_text += f"{table_name.title()}: {total}    "

    count_label = tk.Label(
        content,
        text=count_text,
        font=("Arial", 11, "bold"),
        foreground=PRIMARY_PURPLE,
        background=LIGHT_PURPLE,
        padx=15,
        pady=12
    )

    count_label.pack(
        fill="x",
        pady=(0, 15)
    )

    columns = (
        "created",
        "user",
        "action",
        "description"
    )

    audit_table = ttk.Treeview(
        content,
        columns=columns,
        show="headings"
    )

    audit_table.heading("created", text="Created")
    audit_table.heading("user", text="User ID")
    audit_table.heading("action", text="Action")
    audit_table.heading("description", text="Description")

    for log in audit_logs():

        audit_table.insert(
            "",
            "end",
            values=(
                log["created_at"],
                log["user_id"] or "-",
                log["action"],
                log["description"]
            )
        )

    audit_table.pack(
        fill="both",
        expand=True
    )

    root.mainloop()
