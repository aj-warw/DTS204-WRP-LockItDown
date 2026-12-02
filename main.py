from db import initialise_database
from ui.welcome import open_welcome_page


def main():
    # Create the database tables before opening the application
    initialise_database()

    # Open the welcome page
    open_welcome_page()


if __name__ == "__main__":
    main()
