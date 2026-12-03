import csv
import sys
from collections import Counter

from db import get_connection, init_db
from deduplicator import process_record


def run(csv_path):
    conn = get_connection()          # real database file: records.db
    init_db(conn)

    counts = Counter()
    with open(csv_path, newline="", encoding="utf-8") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            result = process_record(conn, row)
            counts[result["status"]] += 1
            print(f"line {line_no:>2}: {result['status']:<15} | {result['reason']}")

    total = sum(counts.values())
    stored = conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]

    print("\n----- SUMMARY -----")
    print(f"Records processed : {total}")
    print(f"Added (unique)    : {counts['unique']}")
    print(f"Added (false pos.): {counts['false_positive']}")
    print(f"Blocked redundant : {counts['redundant']}")
    print(f"Rejected invalid  : {counts['invalid']}")
    print(f"Rows now in database: {stored}")
    if total:
        print(f"Redundancy removed: {counts['redundant'] / total:.0%} of input")


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "sample_data.csv"
    run(path)