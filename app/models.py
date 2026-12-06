from datetime import date


# -------------------------------------------------------- USER ----------------------------------------------------- #
class User:
    def __init__(
        self,
        user_id,
        name,
        email,
        role,
        manager_id,
        password_hash,
        salt,
        must_change,
        active,
        failed_login_attempts=0,
        account_locked=False
    ):
        self.__user_id = user_id
        self.__name = name
        self.__email = email
        self.__role = role
        self.__manager_id = manager_id
        self.__password_hash = password_hash
        self.__salt = salt
        self.__must_change = must_change
        self.__active = active
        self.__failed_login_attempts = failed_login_attempts
        self.__account_locked = account_locked

    @property
    def user_id(self):
        return self.__user_id

    @property
    def name(self):
        return self.__name

    @property
    def email(self):
        return self.__email

    @property
    def role(self):
        return self.__role

    @property
    def manager_id(self):
        return self.__manager_id

    @property
    def password_hash(self):
        return self.__password_hash

    @property
    def salt(self):
        return self.__salt

    @property
    def must_change(self):
        return bool(self.__must_change)

    @property
    def failed_login_attempts(self):
        return self.__failed_login_attempts

    def is_active(self):
        return bool(self.__active)

    def is_locked(self):
        return bool(self.__account_locked)


# -------------------------------------------------------- COURSE ----------------------------------------------------- #
class Course:
    def __init__(self, course_id, title, description, duration, points_reward):
        self.__course_id = course_id
        self.__title = title
        self.__description = description
        self.__duration = duration
        self.__points_reward = points_reward

    @property
    def course_id(self):
        return self.__course_id

    @property
    def title(self):
        return self.__title

    @property
    def description(self):
        return self.__description

    @property
    def duration(self):
        return self.__duration

    @property
    def points_reward(self):
        return self.__points_reward


# -------------------------------------------------------- LESSON ----------------------------------------------------- #
class Lesson:
    def __init__(self, lesson_id, course_id, title, content, lesson_order):
        self.__lesson_id = lesson_id
        self.__course_id = course_id
        self.__title = title
        self.__content = content
        self.__lesson_order = lesson_order

    @property
    def lesson_id(self):
        return self.__lesson_id

    @property
    def course_id(self):
        return self.__course_id

    @property
    def title(self):
        return self.__title

    @property
    def content(self):
        return self.__content

    @property
    def lesson_order(self):
        return self.__lesson_order


# -------------------------------------------------------- ENROLMENT ----------------------------------------------------- #
class Enrolment:
    def __init__(self, enrolment_id, user_id, course_id, assigned_by, due_date, status, progress_percent, completed_at):
        self.__enrolment_id = enrolment_id
        self.__user_id = user_id
        self.__course_id = course_id
        self.__assigned_by = assigned_by
        self.__due_date = due_date
        self.__status = status
        self.__progress_percent = progress_percent
        self.__completed_at = completed_at

    @property
    def enrolment_id(self):
        return self.__enrolment_id

    @property
    def user_id(self):
        return self.__user_id

    @property
    def course_id(self):
        return self.__course_id

    @property
    def status(self):
        return self.__status

    @property
    def progress_percent(self):
        return self.__progress_percent

    def is_completed(self):
        return self.__status in ("Complete", "Completed")

    def is_overdue(self, today):
        if self.__due_date is None:
            return False
        return today > self.__due_date and not self.is_completed()

    def complete_lesson(self, lesson):
        if lesson.course_id != self.__course_id:
            raise ValueError("Lesson does not belong to this enrolments course")
        return LessonProgress(self.__enrolment_id, lesson.lesson_id, date.today())

    def update_progress(self, completed, total):
        if total <= 0:
            raise ValueError("The total amount of lessons must be greater than 0")
        if completed > total or completed < 0:
            raise ValueError("Invalid number of completed lessons")
        self.__progress_percent = round((completed / total) * 100)


class LessonProgress:
    def __init__(self, enrolment_id, lesson_id, completed_at):
        self.__enrolment_id = enrolment_id
        self.__lesson_id = lesson_id
        self.__completed_at = completed_at


class QuizQuestion:
    def __init__(self, question_id, course_id, question_text):
        self.__question_id = question_id
        self.__course_id = course_id
        self.__question_text = question_text

    @property
    def question_id(self):
        return self.__question_id

    @property
    def course_id(self):
        return self.__course_id

    @property
    def question_text(self):
        return self.__question_text

    def check_answer(self, quiz_option):
        if self.__question_id != quiz_option.question_id:
            raise ValueError("The option does not belong to this question")
        return quiz_option.is_correct


class QuizOption:
    def __init__(self, option_id, question_id, option_text, is_correct):
        self.__option_id = option_id
        self.__question_id = question_id
        self.__option_text = option_text
        self.__is_correct = is_correct

    @property
    def option_id(self):
        return self.__option_id

    @property
    def question_id(self):
        return self.__question_id

    @property
    def option_text(self):
        return self.__option_text

    @property
    def is_correct(self):
        return bool(self.__is_correct)


class QuizAttempt:
    def __init__(self, quiz_attempt_id, enrolment_id, score, total, percent, result, attempted):
        self.__quiz_attempt_id = quiz_attempt_id
        self.__enrolment_id = enrolment_id
        self.__score = score
        self.__total = total
        self.__percent = percent
        self.__result = result
        self.__attempted = attempted

    @property
    def score(self):
        return self.__score

    def calculate_percentage(self):
        if self.__total <= 0:
            raise ValueError("The quiz must contain at least one question")
        if self.__score > self.__total or self.__score < 0:
            raise ValueError("The quiz score is invalid")
        self.__percent = round((self.__score / self.__total) * 100)
        return self.__percent

    def has_passed(self, pass_mark):
        return self.calculate_percentage() >= pass_mark


class Reward:
    def __init__(self, reward_id, badge_name, points_required):
        self.__reward_id = reward_id
        self.__badge_name = badge_name
        self.__points_required = points_required

    def is_unlocked(self, total_points):
        return total_points >= self.__points_required


class UserReward:
    def __init__(self, user_id, reward_id, earned_at):
        self.__user_id = user_id
        self.__reward_id = reward_id
        self.__earned_at = earned_at


class TeamProgress:
    def __init__(self, user_id, employee_name, assigned_courses, completed_courses, overdue_courses):
        self.__user_id = user_id
        self.__employee_name = employee_name
        self.__assigned_courses = assigned_courses
        self.__completed_courses = completed_courses
        self.__overdue_courses = overdue_courses

    @property
    def user_id(self):
        return self.__user_id

    @property
    def employee_name(self):
        return self.__employee_name

    def calculate_completion_percentage(self):
        if self.__assigned_courses <= 0:
            return 0
        return round((self.__completed_courses / self.__assigned_courses) * 100)
