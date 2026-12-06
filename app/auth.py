import hashlib
import secrets

from db import (
    get_user_by_email,
    get_user,
    create_user,
    update_user_password,
    deactivate_user,
    update_failed_login_attempts,
    reset_failed_login_attempts,
    lock_user_account,
    unlock_user_account,
    create_audit_log
)

MAX_FAILED_LOGIN_ATTEMPTS = 5


def hash_password(password):
    if not isinstance(password, str) or password == "":
        raise ValueError("Password must not be empty")

    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac("sha256", password.encode("UTF-8"), salt, 120000)
    return password_hash.hex(), salt.hex()


def verify_password(password, password_hash, salt):
    if not password or not password_hash or not salt:
        return False

    try:
        entered_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("UTF-8"),
            bytes.fromhex(salt),
            120000
        )
        return secrets.compare_digest(entered_hash, bytes.fromhex(password_hash))
    except (ValueError, TypeError):
        return False


def password_is_valid(password):
    return get_password_validation_message(password) is None


def get_password_validation_message(password):
    if not isinstance(password, str) or password == "":
        return "A password must be entered"
    if len(password) < 8:
        return "The password must contain at least 8 characters"
    if not any(character.isupper() for character in password):
        return "The password must contain at least one uppercase letter"
    if not any(character.islower() for character in password):
        return "The password must contain at least one lowercase letter"
    if not any(character.isdigit() for character in password):
        return "The password must contain at least one number"

    special_characters = "!@#$%^&*()-_=+[]{};:,.?/"
    if not any(character in special_characters for character in password):
        return "The password must contain at least one special character"
    return None


def generate_temporary_password():
    required = [
        secrets.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
        secrets.choice("abcdefghijklmnopqrstuvwxyz"),
        secrets.choice("0123456789"),
        secrets.choice("!@#$%^&*")
    ]
    characters = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*"
    required.extend(secrets.choice(characters) for _ in range(8))
    secrets.SystemRandom().shuffle(required)
    return "".join(required)


def authorise_role(user, allowed_roles):
    if user is None or not user.is_active():
        return False
    if isinstance(allowed_roles, str):
        allowed_roles = [allowed_roles]
    return user.role in allowed_roles


def authenticate_user(email, password):
    if not email or not password:
        return None

    user = get_user_by_email(email.strip().lower())
    if user is None:
        return None

    if not user.is_active() or user.is_locked():
        create_audit_log(user.user_id, "LOGIN_BLOCKED", "Login blocked for inactive or locked account")
        return None

    if verify_password(password, user.password_hash, user.salt):
        reset_failed_login_attempts(user.user_id)
        create_audit_log(user.user_id, "LOGIN_SUCCESS", "User successfully logged in")
        return get_user(user.user_id)

    failed_attempts = user.failed_login_attempts + 1
    update_failed_login_attempts(user.user_id, failed_attempts)
    create_audit_log(user.user_id, "LOGIN_FAILED", "An incorrect password was entered")

    if failed_attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
        lock_user_account(user.user_id)
        create_audit_log(user.user_id, "ACCOUNT_LOCKED", "Account locked after too many failed attempts")
    return None


def change_password(user_id, current_password, new_password):
    user = get_user(user_id)
    if user is None or not user.is_active():
        return False
    if not verify_password(current_password, user.password_hash, user.salt):
        return False
    if verify_password(new_password, user.password_hash, user.salt):
        return False
    if not password_is_valid(new_password):
        return False

    password_hash, salt = hash_password(new_password)
    updated = update_user_password(user_id, password_hash, salt, must_change=False)
    if updated:
        reset_failed_login_attempts(user_id)
        unlock_user_account(user_id)
        create_audit_log(user_id, "PASSWORD_CHANGED", "The user changed their password")
    return updated


def reset_user_password(user_id):
    user = get_user(user_id)
    if user is None or not user.is_active():
        return None

    temporary_password = generate_temporary_password()
    password_hash, salt = hash_password(temporary_password)
    if not update_user_password(user_id, password_hash, salt, must_change=True):
        return None

    unlock_user_account(user_id)
    create_audit_log(user_id, "PASSWORD_RESET", "Password reset and change required at next login")
    return temporary_password


def register_user(name, email, role, manager_id=None, password=None):
    if not name or not email or role not in ("Admin", "Manager", "Employee"):
        return None

    email = email.strip().lower()
    if get_user_by_email(email) is not None:
        return None

    temporary_password = password or generate_temporary_password()
    if not password_is_valid(temporary_password):
        return None

    password_hash, salt = hash_password(temporary_password)
    user_id = create_user(name, email, role, manager_id, password_hash, salt, must_change=True)
    if not user_id:
        return None

    create_audit_log(user_id, "ACCOUNT_CREATED", "A new user account was created")
    return user_id, temporary_password


def disable_user_account(user_id):
    if deactivate_user(user_id):
        create_audit_log(user_id, "ACCOUNT_DEACTIVATED", "The user account was deactivated")
        return True
    return False


def administrator_unlock_account(admin_user, user_id):
    if not authorise_role(admin_user, "Admin"):
        return False
    if unlock_user_account(user_id):
        create_audit_log(user_id, "ACCOUNT_UNLOCKED", "Account unlocked by an administrator")
        return True
    return False


# ------------------------------------------------ ADDITIONAL ADMINISTRATOR FUNCTIONS ----------------------------------------------------- #
def administrator_reset_password(admin_user, user_id):

    if not authorise_role(admin_user, "Admin"):

        return None

    temporary_password = reset_user_password(
        user_id
    )

    if temporary_password is not None:

        create_audit_log(
            user_id,
            "PASSWORD_RESET_BY_ADMIN",
            f"Password reset by administrator user ID {admin_user.user_id}"
        )

    return temporary_password


def administrator_reactivate_account(admin_user, user_id):

    from db import reactivate_user

    if not authorise_role(admin_user, "Admin"):

        return False

    reactivated = reactivate_user(
        user_id
    )

    if reactivated:

        create_audit_log(
            user_id,
            "ACCOUNT_REACTIVATED",
            f"Account reactivated by administrator user ID {admin_user.user_id}"
        )

    return reactivated


def administrator_update_user(
    admin_user,
    user_id,
    name,
    email,
    role,
    manager_id
):

    from db import update_user_details

    if not authorise_role(admin_user, "Admin"):

        return False

    if name.strip() == "" or email.strip() == "":

        return False

    if "@" not in email or "." not in email.split("@")[-1]:

        return False

    if role not in ("Admin", "Manager", "Employee"):

        return False

    if role != "Employee":

        manager_id = None

    updated = update_user_details(
        user_id,
        name.strip(),
        email.strip().lower(),
        role,
        manager_id
    )

    if updated:

        create_audit_log(
            user_id,
            "USER_UPDATED",
            f"User details updated by administrator user ID {admin_user.user_id}"
        )

    return updated
