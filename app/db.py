import sqlite3
from pathlib import Path
from datetime import date
from models import User

PROJECT_FOLDER = Path(__file__).resolve().parent

DATABASE_NAME = (
    PROJECT_FOLDER.parent
    / "data"
    / "lockitdown.db"
)


def get_connection():
    connection = sqlite3.connect(str(DATABASE_NAME))
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialise_database():
    connection = get_connection()

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS user (
                user_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                role TEXT NOT NULL,
                manager_id INTEGER,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                must_change BOOLEAN NOT NULL DEFAULT true,
                active BOOLEAN NOT NULL DEFAULT true,
                failed_login_attempts INTEGER NOT NULL DEFAULT 0,
                account_locked BOOLEAN NOT NULL DEFAULT false,
                FOREIGN KEY (manager_id) REFERENCES user(user_id)
            );

            CREATE TABLE IF NOT EXISTS course (
                course_id INTEGER PRIMARY KEY,
                title TEXT UNIQUE NOT NULL,
                description TEXT,
                duration TEXT NOT NULL,
                points_reward INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS lesson (
                lesson_id INTEGER PRIMARY KEY,
                course_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                lesson_order INTEGER NOT NULL,
                FOREIGN KEY (course_id) REFERENCES course(course_id),
                UNIQUE(course_id, lesson_order)
            );

            CREATE TABLE IF NOT EXISTS enrolment (
                enrolment_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                assigned_by INTEGER,
                due_date TEXT,
                status TEXT NOT NULL,
                progress_percent INTEGER NOT NULL,
                completed_at TEXT,
                FOREIGN KEY (user_id) REFERENCES user(user_id),
                FOREIGN KEY (course_id) REFERENCES course(course_id),
                FOREIGN KEY (assigned_by) REFERENCES user(user_id),
                UNIQUE(user_id, course_id)
            );

            CREATE TABLE IF NOT EXISTS lessonprogress (
                enrolment_id INTEGER NOT NULL,
                lesson_id INTEGER NOT NULL,
                completed_at TEXT NOT NULL,
                PRIMARY KEY (enrolment_id, lesson_id),
                FOREIGN KEY (enrolment_id) REFERENCES enrolment(enrolment_id),
                FOREIGN KEY (lesson_id) REFERENCES lesson(lesson_id)
            );

            CREATE TABLE IF NOT EXISTS quizquestion (
                question_id INTEGER PRIMARY KEY,
                course_id INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                FOREIGN KEY (course_id) REFERENCES course(course_id)
            );

            CREATE TABLE IF NOT EXISTS quizoption (
                option_id INTEGER PRIMARY KEY,
                question_id INTEGER NOT NULL,
                option_text TEXT NOT NULL,
                is_correct BOOLEAN NOT NULL,
                FOREIGN KEY (question_id) REFERENCES quizquestion(question_id)
            );

            CREATE TABLE IF NOT EXISTS quizattempt (
                quiz_attempt_id INTEGER PRIMARY KEY,
                enrolment_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                percent INTEGER NOT NULL,
                result TEXT NOT NULL,
                attempted TEXT NOT NULL,
                FOREIGN KEY (enrolment_id) REFERENCES enrolment(enrolment_id)
            );

            CREATE TABLE IF NOT EXISTS reward (
                reward_id INTEGER PRIMARY KEY,
                badge_name TEXT UNIQUE NOT NULL,
                points_required INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS userreward (
                user_id INTEGER NOT NULL,
                reward_id INTEGER NOT NULL,
                earned_at TEXT NOT NULL,
                PRIMARY KEY (user_id, reward_id),
                FOREIGN KEY (user_id) REFERENCES user(user_id),
                FOREIGN KEY (reward_id) REFERENCES reward(reward_id)
            );

            CREATE TABLE IF NOT EXISTS audit_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                description TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user(user_id)
            );
        """)
        connection.commit()
    finally:
        connection.close()


# ------------------------------------------------ USER ----------------------------------------------------- #
def create_user(name, email, role, manager_id, password_hash, salt, must_change=True):
    connection = get_connection()
    try:
        cursor = connection.execute("""
            INSERT INTO user (
                name, email, role, manager_id, password_hash, salt,
                must_change, active, failed_login_attempts, account_locked
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, 0, 0)
        """, (name, email, role, manager_id, password_hash, salt, int(must_change)))
        connection.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        connection.close()


def _build_user(returned):
    if returned is None:
        return None
    return User(
        user_id=returned[0], name=returned[1], email=returned[2], role=returned[3],
        manager_id=returned[4], password_hash=returned[5], salt=returned[6],
        must_change=bool(returned[7]), active=bool(returned[8]),
        failed_login_attempts=returned[9], account_locked=bool(returned[10])
    )


def get_user(user_id):
    connection = get_connection()
    try:
        returned = connection.execute("""
            SELECT user_id, name, email, role, manager_id, password_hash, salt,
                   must_change, active, failed_login_attempts, account_locked
            FROM user WHERE user_id = ?
        """, (user_id,)).fetchone()
        return _build_user(returned)
    finally:
        connection.close()


def get_user_by_email(email):
    connection = get_connection()
    try:
        returned = connection.execute("""
            SELECT user_id, name, email, role, manager_id, password_hash, salt,
                   must_change, active, failed_login_attempts, account_locked
            FROM user WHERE LOWER(email) = LOWER(?)
        """, (email,)).fetchone()
        return _build_user(returned)
    finally:
        connection.close()


def update_user_password(user_id, password_hash, salt, must_change=False):
    return execute_change("""
        UPDATE user SET password_hash = ?, salt = ?, must_change = ? WHERE user_id = ?
    """, (password_hash, salt, int(must_change), user_id)) > 0


def deactivate_user(user_id):
    return execute_change("UPDATE user SET active = 0 WHERE user_id = ?", (user_id,)) > 0


def update_failed_login_attempts(user_id, failed_login_attempts):
    return execute_change("UPDATE user SET failed_login_attempts = ? WHERE user_id = ?", (failed_login_attempts, user_id)) > 0


def reset_failed_login_attempts(user_id):
    return update_failed_login_attempts(user_id, 0)


def lock_user_account(user_id):
    return execute_change("UPDATE user SET account_locked = 1 WHERE user_id = ?", (user_id,)) > 0


def unlock_user_account(user_id):
    return execute_change("UPDATE user SET account_locked = 0, failed_login_attempts = 0 WHERE user_id = ?", (user_id,)) > 0


def create_audit_log(user_id, action, description):
    return execute_change("INSERT INTO audit_logs (user_id, action, description) VALUES (?, ?, ?)", (user_id, action, description))


# ------------------------------------------------ GENERAL QUERY HELPERS ----------------------------------------------------- #
def dictionary_rows(sql, parameters=()):
    connection = get_connection()
    try:
        connection.row_factory = sqlite3.Row
        return [dict(row) for row in connection.execute(sql, parameters).fetchall()]
    finally:
        connection.close()


def dictionary_row(sql, parameters=()):
    returned = dictionary_rows(sql, parameters)
    return returned[0] if returned else None


def execute_change(sql, parameters=()):
    connection = get_connection()
    try:
        cursor = connection.execute(sql, parameters)
        connection.commit()
        return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
    finally:
        connection.close()


# ------------------------------------------------ TRAINING READS ----------------------------------------------------- #
def all_courses():
    return dictionary_rows("SELECT * FROM course ORDER BY title")


def course(course_id):
    return dictionary_row("SELECT * FROM course WHERE course_id = ?", (course_id,))


def lessons(course_id):
    return dictionary_rows("SELECT * FROM lesson WHERE course_id = ? ORDER BY lesson_order", (course_id,))


def user_enrolments(user_id):
    return dictionary_rows("""
        SELECT e.*, c.title, c.description, c.duration, c.points_reward,
               (SELECT score || '/' || total FROM quizattempt q
                WHERE q.enrolment_id = e.enrolment_id
                ORDER BY q.quiz_attempt_id DESC LIMIT 1) AS latest_score,
               (SELECT attempted FROM quizattempt q
                WHERE q.enrolment_id = e.enrolment_id
                ORDER BY q.quiz_attempt_id DESC LIMIT 1) AS updated
        FROM enrolment e
        JOIN course c ON c.course_id = e.course_id
        WHERE e.user_id = ?
        ORDER BY e.due_date
    """, (user_id,))


def user_course_enrolment(user_id, course_id):
    return dictionary_row("SELECT * FROM enrolment WHERE user_id = ? AND course_id = ?", (user_id, course_id))


def completed_lessons(enrolment_id):
    returned = dictionary_rows("SELECT lesson_id FROM lessonprogress WHERE enrolment_id = ?", (enrolment_id,))
    return {row["lesson_id"] for row in returned}


def complete_lesson(enrolment_id, lesson_id):
    return execute_change("""
        INSERT OR IGNORE INTO lessonprogress (enrolment_id, lesson_id, completed_at)
        VALUES (?, ?, ?)
    """, (enrolment_id, lesson_id, date.today().isoformat()))


def update_enrolment_progress(enrolment_id, progress, status, completed_at=None):
    return execute_change("""
        UPDATE enrolment SET progress_percent = ?, status = ?, completed_at = ?
        WHERE enrolment_id = ?
    """, (progress, status, completed_at, enrolment_id))


def questions(course_id):
    return dictionary_rows("SELECT * FROM quizquestion WHERE course_id = ? ORDER BY question_id", (course_id,))


def options(question_id):
    return dictionary_rows("SELECT * FROM quizoption WHERE question_id = ? ORDER BY option_id", (question_id,))


def record_attempt(enrolment_id, score, total, percent, result):
    return execute_change("""
        INSERT INTO quizattempt (enrolment_id, score, total, percent, result, attempted)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (enrolment_id, score, total, percent, result, date.today().isoformat()))


def rewards(user_id):
    return dictionary_rows("""
        SELECT r.*, ur.earned_at FROM userreward ur
        JOIN reward r ON r.reward_id = ur.reward_id
        WHERE ur.user_id = ?
    """, (user_id,))


def progress_summary(user_id):
    enrolments = user_enrolments(user_id)
    completed = sum(1 for item in enrolments if item["status"].lower() in ("complete", "completed"))
    progress = round(sum(item["progress_percent"] for item in enrolments) / len(enrolments)) if enrolments else 0
    points = sum(item["points_reward"] for item in enrolments if item["status"].lower() in ("complete", "completed"))
    scores = dictionary_rows("""
        SELECT q.percent FROM quizattempt q
        JOIN enrolment e ON e.enrolment_id = q.enrolment_id
        WHERE e.user_id = ?
    """, (user_id,))
    average_score = round(sum(item["percent"] for item in scores) / len(scores)) if scores else 0
    return {"total": len(enrolments), "completed": completed, "progress": progress, "points": points, "average_score": average_score}


# ------------------------------------------------ MANAGER READS ----------------------------------------------------- #
def manager_employees(manager_id):
    return dictionary_rows("SELECT user_id, name, email FROM user WHERE manager_id = ? AND role = 'Employee' AND active = 1 ORDER BY name", (manager_id,))


def employee_team_rows(manager_id):
    return dictionary_rows("""
        SELECT u.user_id, u.name, u.email, COUNT(e.enrolment_id) AS assigned,
               COALESCE(ROUND(AVG(e.progress_percent)), 0) AS progress,
               SUM(CASE WHEN LOWER(e.status) IN ('complete', 'completed') THEN 1 ELSE 0 END) AS completed,
               SUM(CASE WHEN e.due_date < DATE('now') AND LOWER(e.status) NOT IN ('complete', 'completed') THEN 1 ELSE 0 END) AS overdue
        FROM user u LEFT JOIN enrolment e ON e.user_id = u.user_id
        WHERE u.manager_id = ? AND u.role = 'Employee'
        GROUP BY u.user_id ORDER BY u.name
    """, (manager_id,))


def manager_activity(manager_id):
    return dictionary_rows("""
        SELECT u.name, c.title,
               CASE
                   WHEN e.due_date < DATE('now')
                   AND LOWER(e.status) NOT IN ('complete', 'completed')
                   THEN 'Overdue'
                   WHEN e.due_date <= DATE('now', '+7 day')
                   AND LOWER(e.status) NOT IN ('complete', 'completed')
                   THEN 'Due Soon'
                   ELSE e.status
               END AS status,
               e.due_date, e.progress_percent
        FROM enrolment e JOIN user u ON u.user_id = e.user_id
        JOIN course c ON c.course_id = e.course_id
        WHERE u.manager_id = ? ORDER BY COALESCE(e.completed_at, e.due_date) DESC
    """, (manager_id,))


def assign_course(employee_id, course_id, manager_id, due_date):
    return execute_change("""
        INSERT INTO enrolment (user_id, course_id, assigned_by, due_date, status, progress_percent, completed_at)
        VALUES (?, ?, ?, ?, 'Not Started', 0, NULL)
    """, (employee_id, course_id, manager_id, due_date))


# ------------------------------------------------ ADMIN READS ----------------------------------------------------- #
def all_users(search=""):
    term = f"%{search}%"
    return dictionary_rows("""
        SELECT u.user_id, u.name, u.email, u.role, u.active, u.account_locked,
               m.name AS manager_name
        FROM user u LEFT JOIN user m ON m.user_id = u.manager_id
        WHERE u.name LIKE ? OR u.email LIKE ? ORDER BY u.name
    """, (term, term))


def users_by_role(role):
    return dictionary_rows("SELECT user_id, name, email FROM user WHERE role = ? AND active = 1 ORDER BY name", (role,))


def update_manager(employee_id, manager_id):
    return execute_change("UPDATE user SET manager_id = ? WHERE user_id = ?", (manager_id, employee_id))


def system_counts():
    tables = ["user", "course", "lesson", "enrolment", "quizattempt", "audit_logs"]
    return {table: dictionary_row(f"SELECT COUNT(*) AS count FROM {table}")["count"] for table in tables}


def audit_logs():
    return dictionary_rows("SELECT * FROM audit_logs ORDER BY created_at DESC, log_id DESC LIMIT 100")


# ------------------------------------------------ ADDITIONAL UI READ FUNCTIONS ----------------------------------------------------- #
def get_all_courses():

    returned = all_courses()

    return [
        (
            course["course_id"],
            course["title"],
            course["description"],
            course["duration"],
            course["points_reward"]
        )
        for course in returned
    ]


def get_user_enrolments(user_id):

    returned = user_enrolments(user_id)

    return [
        (
            enrolment["enrolment_id"],
            enrolment["course_id"],
            enrolment["title"],
            enrolment["due_date"],
            enrolment["status"],
            enrolment["progress_percent"],
            enrolment["completed_at"],
            enrolment["points_reward"],
            enrolment["latest_score"],
            enrolment["updated"]
        )
        for enrolment in returned
    ]


def get_user_training_summary(user_id):

    summary = progress_summary(user_id)

    return {
        "assigned_courses": summary["total"],
        "completed_courses": summary["completed"],
        "overall_progress": summary["progress"],
        "points": summary["points"],
        "average_score": summary["average_score"]
    }


def get_user_rewards(user_id):

    returned = rewards(user_id)

    return [
        (
            reward["badge_name"],
            reward["points_required"],
            reward["earned_at"]
        )
        for reward in returned
    ]


def get_course_lessons(course_id):

    returned = lessons(course_id)

    return [
        (
            lesson["lesson_id"],
            lesson["course_id"],
            lesson["title"],
            lesson["content"],
            lesson["lesson_order"]
        )
        for lesson in returned
    ]


def get_user_course_enrolment(user_id, course_id):

    enrolment = user_course_enrolment(user_id, course_id)

    course_record = course(course_id)

    if enrolment is None or course_record is None:

        return None

    return (
        enrolment["enrolment_id"],
        enrolment["user_id"],
        enrolment["course_id"],
        course_record["title"],
        enrolment["assigned_by"],
        enrolment["due_date"],
        enrolment["status"],
        enrolment["progress_percent"],
        enrolment["completed_at"]
    )


def get_completed_lesson_ids(enrolment_id):

    return list(
        completed_lessons(enrolment_id)
    )


def create_lesson_progress(enrolment_id, lesson_id, completed_at):

    return execute_change(
        """
            INSERT OR IGNORE INTO lessonprogress (
                enrolment_id,
                lesson_id,
                completed_at
            )
            VALUES (?, ?, ?)
        """,
        (
            enrolment_id,
            lesson_id,
            completed_at
        )
    )


def update_enrolment(
    enrolment_id,
    due_date,
    status,
    progress_percent,
    completed_at
):

    return execute_change(
        """
            UPDATE enrolment
            SET due_date = ?,
                status = ?,
                progress_percent = ?,
                completed_at = ?
            WHERE enrolment_id = ?
        """,
        (
            due_date,
            status,
            progress_percent,
            completed_at,
            enrolment_id
        )
    ) > 0


def get_course_quiz_questions(course_id):

    from models import QuizQuestion

    returned = questions(course_id)

    return [
        QuizQuestion(
            question_id=question["question_id"],
            course_id=question["course_id"],
            question_text=question["question_text"]
        )
        for question in returned
    ]


def get_question_options(question_id):

    from models import QuizOption

    returned = options(question_id)

    return [
        QuizOption(
            option_id=option["option_id"],
            question_id=option["question_id"],
            option_text=option["option_text"],
            is_correct=bool(option["is_correct"])
        )
        for option in returned
    ]


def create_quiz_attempt(
    enrolment_id,
    score,
    total,
    percent,
    result,
    attempted
):

    return execute_change(
        """
            INSERT INTO quizattempt (
                enrolment_id,
                score,
                total,
                percent,
                result,
                attempted
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            enrolment_id,
            score,
            total,
            percent,
            result,
            attempted
        )
    )


# ------------------------------------------------ ADDITIONAL ACCOUNT MANAGEMENT ----------------------------------------------------- #
def reactivate_user(user_id):

    return execute_change(
        "UPDATE user SET active = 1 WHERE user_id = ?",
        (user_id,)
    ) > 0


def update_user_details(
    user_id,
    name,
    email,
    role,
    manager_id
):

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
                UPDATE user
                SET name = ?,
                    email = ?,
                    role = ?,
                    manager_id = ?
                WHERE user_id = ?
            """,
            (
                name,
                email,
                role,
                manager_id,
                user_id
            )
        )

        connection.commit()

        return cursor.rowcount > 0

    except sqlite3.IntegrityError:

        return False

    finally:

        connection.close()


def get_user_account_details(user_id):

    return dictionary_row(
        """
            SELECT user_id, name, email, role, manager_id,
                   active, account_locked
            FROM user
            WHERE user_id = ?
        """,
        (user_id,)
    )


def change_enrolment_due_date(enrolment_id, due_date):

    return execute_change(
        "UPDATE enrolment SET due_date = ? WHERE enrolment_id = ?",
        (due_date, enrolment_id)
    ) > 0


def get_quiz_attempt_history(user_id):

    returned = dictionary_rows(
        """
            SELECT c.title, q.score, q.total, q.percent,
                   q.result, q.attempted
            FROM quizattempt q
            JOIN enrolment e ON e.enrolment_id = q.enrolment_id
            JOIN course c ON c.course_id = e.course_id
            WHERE e.user_id = ?
            ORDER BY q.attempted DESC, q.quiz_attempt_id DESC
        """,
        (user_id,)
    )

    return [
        (
            attempt["title"],
            attempt["score"],
            attempt["total"],
            attempt["percent"],
            attempt["result"],
            attempt["attempted"]
        )
        for attempt in returned
    ]

