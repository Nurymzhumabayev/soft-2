"""
validators.py
User input validation (R7).
"""

import re


def validate_email(email: str) -> bool:
    """Validates an email address format."""
    pattern = r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$"
    return bool(re.match(pattern, email.strip()))


def validate_not_empty(value: str, field_name: str = "Field") -> str:
    """
    Checks that the string is not empty.
    Returns an empty string if OK, otherwise an error message.
    """
    if not value or not value.strip():
        return f"{field_name} cannot be empty."
    return ""


def validate_positive_int(value: str, field_name: str = "Value") -> str:
    """
    Checks that the string is a positive integer.
    Returns an empty string if OK, otherwise an error message.
    """
    try:
        num = int(value)
        if num <= 0:
            return f"{field_name} must be a positive number."
        return ""
    except ValueError:
        return f"{field_name} must be an integer."


def validate_date(date_str: str) -> str:
    """
    Validates the date format YYYY-MM-DD.
    Returns an empty string if OK or if the field is empty.
    """
    if not date_str or not date_str.strip():
        return ""  # optional field
    pattern = r"^\d{4}-\d{2}-\d{2}$"
    if not re.match(pattern, date_str.strip()):
        return "Date must be in YYYY-MM-DD format."
    return ""


def validate_course_code(code: str) -> str:
    """
    Validates the course code format (e.g. CS101, MATH202).
    Returns an empty string if OK, otherwise an error message.
    """
    if not code or not code.strip():
        return "Course code cannot be empty."
    if len(code.strip()) < 2:
        return "Course code is too short."
    return ""


def validate_student_form(first_name: str, last_name: str,
                          email: str, dob: str = "") -> list[str]:
    """
    Comprehensive student form validation.
    Returns a list of errors (empty if OK).
    """
    errors = []
    err = validate_not_empty(first_name, "First Name")
    if err:
        errors.append(err)
    err = validate_not_empty(last_name, "Last Name")
    if err:
        errors.append(err)
    if not email or not email.strip():
        errors.append("Email cannot be empty.")
    elif not validate_email(email):
        errors.append("Invalid email format.")
    err = validate_date(dob)
    if err:
        errors.append(err)
    return errors


def validate_teacher_form(first_name: str, last_name: str,
                          email: str) -> list[str]:
    """Comprehensive teacher form validation."""
    errors = []
    err = validate_not_empty(first_name, "First Name")
    if err:
        errors.append(err)
    err = validate_not_empty(last_name, "Last Name")
    if err:
        errors.append(err)
    if not email or not email.strip():
        errors.append("Email cannot be empty.")
    elif not validate_email(email):
        errors.append("Invalid email format.")
    return errors


def validate_course_form(code: str, name: str, credits: str) -> list[str]:
    """Comprehensive course form validation."""
    errors = []
    err = validate_course_code(code)
    if err:
        errors.append(err)
    err = validate_not_empty(name, "Course Name")
    if err:
        errors.append(err)
    err = validate_positive_int(credits, "Credits")
    if err:
        errors.append(err)
    return errors
