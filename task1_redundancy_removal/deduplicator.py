from rapidfuzz import fuzz

from cleaning import fingerprint, normalize, validate
from db import get_connection, init_db

NAME_SAME = 85      # name similarity (%) that counts as "same person"
NAME_SIMILAR = 90   # name similarity (%) that is worth flagging


def find_candidates(conn, n):
    """Fetch only records that could possibly match (fast, uses indexes)."""
    return conn.execute(
        """SELECT * FROM records
           WHERE email_norm = ? OR phone_norm = ? OR name_norm LIKE ?""",
        (n["email_norm"], n["phone_norm"], n["name_norm"][:1] + "%"),
    ).fetchall()


def classify(n, candidates):
    """Return (status, reason, matched_id) for a new, valid record."""
    flagged = None

    for row in candidates:
        sim = fuzz.token_sort_ratio(n["name_norm"], row["name_norm"])
        same_email = n["email_norm"] == row["email_norm"]
        same_phone = n["phone_norm"] == row["phone_norm"]

        if same_email:
            return "redundant", f"same email as record {row['id']}", row["id"]

        if same_phone and sim >= NAME_SAME:
            return (
                "redundant",
                f"same phone and similar name ({sim:.0f}%) as record {row['id']}",
                row["id"],
            )

        if flagged is None:
            if same_phone:
                flagged = (
                    "false_positive",
                    f"shares phone with record {row['id']} but name differs ({sim:.0f}%)",
                    row["id"],
                )
            elif sim >= NAME_SIMILAR:
                flagged = (
                    "false_positive",
                    f"name {sim:.0f}% similar to record {row['id']} but email and phone differ",
                    row["id"],
                )

    if flagged:
        return flagged
    return "unique", "no similar record found", None


def process_record(conn, record):
    """Validate, check for duplicates, add if allowed, and log the decision."""
    problems = validate(record)

    if problems:
        status, reason, matched = "invalid", "; ".join(problems), None
    else:
        n = normalize(record)
        fp = fingerprint(n)
        exists = conn.execute(
            "SELECT id FROM records WHERE fingerprint = ?", (fp,)
        ).fetchone()

        if exists:
            status, reason, matched = "redundant", "exact duplicate", exists["id"]
        else:
            status, reason, matched = classify(n, find_candidates(conn, n))
            if status in ("unique", "false_positive"):
                conn.execute(
                    """INSERT INTO records
                       (name, email, phone, city, name_norm, email_norm, phone_norm, fingerprint)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        record["name"], record["email"], record["phone"],
                        record.get("city", ""),
                        n["name_norm"], n["email_norm"], n["phone_norm"], fp,
                    ),
                )

    conn.execute(
        """INSERT INTO review_log
           (raw_name, raw_email, raw_phone, raw_city, status, reason, matched_id)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            record.get("name"), record.get("email"), record.get("phone"),
            record.get("city"), status, reason, matched,
        ),
    )
    conn.commit()

    return {
        "status": status,
        "reason": reason,
        "matched_id": matched,
        "added": status in ("unique", "false_positive"),
    }


if __name__ == "__main__":
    conn = get_connection(":memory:")   # temporary database, discarded after the run
    init_db(conn)

    samples = [
        {"name": "Rahul Sharma", "email": "rahul@mail.com", "phone": "9876543210", "city": "Delhi"},
        {"name": "rahul  sharma", "email": "RAHUL@mail.com", "phone": "+91 98765 43210", "city": "Delhi"},
        {"name": "Rahul Sharma", "email": "rahul.s@mail.com", "phone": "9123456780", "city": "Pune"},
        {"name": "Rahul Sharmaa", "email": "rahul@mail.com", "phone": "9000000001", "city": "Delhi"},
        {"name": "Priya Verma", "email": "priya@mail.com", "phone": "9988776655", "city": "Jaipur"},
        {"name": "Priya Verma", "email": "priya2@mail.com", "phone": "9988776655", "city": "Jaipur"},
        {"name": "Amit Kumar", "email": "amit@mail.com", "phone": "9988776655", "city": "Jaipur"},
        {"name": "A", "email": "not-an-email", "phone": "1", "city": ""},
    ]

    for i, rec in enumerate(samples, start=1):
        result = process_record(conn, rec)
        print(f"{i}. {result['status']:<15} added={str(result['added']):<5} | {result['reason']}")