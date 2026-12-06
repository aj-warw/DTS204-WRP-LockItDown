from getpass import getpass

from auth import register_user
from db import initialise_database, dictionary_row


def main():

    initialise_database()

    admin_count = dictionary_row(
        "SELECT COUNT(*) AS count FROM user WHERE role = 'Admin'"
    )["count"]

    if admin_count > 0:

        print("An Administrator account already exists.")

        return

    name = input("Administrator name: ").strip()

    email = input("Administrator email: ").strip()

    password = getpass("Temporary password: ")

    result = register_user(
        name,
        email,
        "Admin",
        None,
        password
    )

    if result is None:

        print("The Administrator account could not be created.")

        return

    print("The first Administrator account was created successfully.")


if __name__ == "__main__":

    main()
