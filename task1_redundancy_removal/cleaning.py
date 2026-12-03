import hashlib
import re

EMAIL_PATTERN = re.compile(r"^[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}$")


def norm_name(name):
    # lowercase, remove punctuation, collapse extra spaces
    name = re.sub(r"[^a-z\s]", " ", str(name).lower())
    return " ".join(name.split())


def norm_email(email):
    return str(email).strip().lower()


def norm_phone(phone):
    # keep digits only, then take the last 10 (drops +91, spaces, dashes)
    digits = re.sub(r"\D", "", str(phone))
    return digits[-10:]


def validate(record):
    """Return a list of problems. An empty list means the record is valid."""
    problems = []

    if len(norm_name(record.get("name", ""))) < 2:
        problems.append("name is missing or too short")

    if not EMAIL_PATTERN.match(norm_email(record.get("email", ""))):
        problems.append("email is invalid")

    if len(norm_phone(record.get("phone", ""))) != 10:
        problems.append("phone must have 10 digits")

    return problems


def normalize(record):
    return {
        "name_norm": norm_name(record["name"]),
        "email_norm": norm_email(record["email"]),
        "phone_norm": norm_phone(record["phone"]),
    }


def fingerprint(n):
    # one short ID for the whole record; identical records give identical IDs
    text = f"{n['name_norm']}|{n['email_norm']}|{n['phone_norm']}"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


if __name__ == "__main__":
    good = {"name": "  Rahul  SHARMA ", "email": "Rahul@Mail.com", "phone": "+91 98765-43210"}
    bad = {"name": "A", "email": "not-an-email", "phone": "123"}

    print("good problems:", validate(good))
    print("good normalized:", normalize(good))
    print("bad problems:", validate(bad))