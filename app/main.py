from db import initialise_database
from ui.login import open_welcome_page


def main():

    initialise_database()

    open_welcome_page()


if __name__ == "__main__":

    main()
