import tkinter as tk
from pathlib import Path

from ui.login import open_login_page

BACKGROUND_COLOUR = "#FFFFFF"
PRIMARY_PURPLE = "#7A3FF2"
DARK_PURPLE = "#4D2397"
TEXT_COLOUR = "#1F1630"
SECONDARY_TEXT_COLOUR = "#6B6474"
BUTTON_HOVER_COLOUR = "#6930DB"


def open_login(root):
    # Close the welcome screen before opening the login page
    root.destroy()
    open_login_page()


def create_logo(parent):

    project_folder = Path(__file__).resolve().parent.parent
    logo_path = project_folder / "assets" / "Logo.png"

    try:
        logo_image = tk.PhotoImage(file=str(logo_path))

        # Ensure image proportions are maintained
        if logo_image.width() > 500:
            scale = max(1, logo_image.width() // 500)
            logo_image = logo_image.subsample(scale, scale)

        logo_label = tk.Label(
            parent,
            image=logo_image,
            background=BACKGROUND_COLOUR,
            borderwidth=0
        )
      
        logo_label.image = logo_image

    except tk.TclError:
        logo_label = tk.Label(
            parent,
            text="LOCK IT DOWN",
            font=("Arial", 30, "bold"),
            foreground=DARK_PURPLE,
            background=BACKGROUND_COLOUR
        )

    logo_label.pack(pady=(0, 15))


def create_button(parent, text, command):
    button = tk.Button(
        parent,
        text=text,
        command=command,
        font=("Arial", 11, "bold"),
        foreground="#FFFFFF",
        background=PRIMARY_PURPLE,
        activeforeground="#FFFFFF",
        activebackground=BUTTON_HOVER_COLOUR,
        width=22,
        height=2,
        cursor="hand2",
        relief="flat",
        borderwidth=0
    )

    button.bind(
        "<Enter>",
        lambda event: button.config(background=BUTTON_HOVER_COLOUR)
    )

    button.bind(
        "<Leave>",
        lambda event: button.config(background=PRIMARY_PURPLE)
    )

    return button


def open_welcome_page():
    root = tk.Tk()

    root.title("Lock IT Down")
    root.geometry("1000x650")
    root.minsize(800, 550)
    root.configure(background=BACKGROUND_COLOUR)

    # Keep window content central
    main_frame = tk.Frame(
        root,
        background=BACKGROUND_COLOUR
    )
    main_frame.place(
        relx=0.5,
        rely=0.47,
        anchor="center"
    )

    create_logo(main_frame)

    title_label = tk.Label(
        main_frame,
        text="LOCK IT DOWN",
        font=("Arial", 26, "bold"),
        foreground=DARK_PURPLE,
        background=BACKGROUND_COLOUR
    )
    title_label.pack(pady=(0, 8))

    subtitle_label = tk.Label(
        main_frame,
        text="Security Awareness Training Platform",
        font=("Arial", 13, "bold"),
        foreground=TEXT_COLOUR,
        background=BACKGROUND_COLOUR
    )
    subtitle_label.pack(pady=(0, 20))

    description_label = tk.Label(
        main_frame,
        text=(
            "Build practical cybersecurity knowledge through interactive "
            "training,\nquizzes and progress-based learning."
        ),
        font=("Arial", 11),
        foreground=SECONDARY_TEXT_COLOUR,
        background=BACKGROUND_COLOUR,
        justify="center",
        wraplength=600
    )
    description_label.pack(pady=(0, 30))

    get_started_button = create_button(
        main_frame,
        "Get Started",
        lambda: open_login(root)
    )
    get_started_button.pack()

    # Allow Enter to activate the main action
    root.bind(
        "<Return>",
        lambda event: open_login(root)
    )

    root.mainloop()
