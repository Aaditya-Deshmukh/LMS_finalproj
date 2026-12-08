import re
from datetime import date


class ValidationError(ValueError):
    pass


def required(values, key, label, limit):
    value = values.get(key, "").strip()
    if not value or len(value) > limit:
        raise ValidationError(f"{label} must contain 1 to {limit} characters.")
    return value


def positive_int(value, label):
    if not re.fullmatch(r"[0-9]{1,10}", str(value)) or not 0 < int(value) <= 2147483647:
        raise ValidationError(f"{label} must be a positive whole number.")
    return int(value)


def date_value(value, label):
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise ValueError
        result = date.fromisoformat(value)
        if result.year < 1000:
            raise ValueError
        return result
    except (TypeError, ValueError):
        raise ValidationError(f"Enter a valid {label.lower()}.") from None


def email(value):
    if not re.fullmatch(r"[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+", value):
        raise ValidationError("Enter a valid email address.")
    return value


def phone(value):
    if not re.fullmatch(r"\+?[0-9 ()\-.]+", value) or not 7 <= sum(c.isdigit() for c in value) <= 15:
        raise ValidationError("Enter a phone number with 7 to 15 digits.")
    return value


def isbn(value):
    if not re.fullmatch(r"(?:[0-9]{13}|[0-9]{9}[0-9Xx])", value):
        raise ValidationError("Enter a 10- or 13-character ISBN without hyphens.")
    return value.upper()
