import unittest

from db import get_connection, init_db
from deduplicator import process_record

BASE = {"name": "Rahul Sharma", "email": "rahul@mail.com", "phone": "9876543210", "city": "Delhi"}


def count_rows(conn):
    return conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]


class DedupTests(unittest.TestCase):
    def setUp(self):
        # fresh temporary database for every test
        self.conn = get_connection(":memory:")
        init_db(self.conn)
        process_record(self.conn, dict(BASE))

    def test_unique_record_is_added(self):
        rec = {"name": "Priya Verma", "email": "priya@mail.com", "phone": "9988776655", "city": "Jaipur"}
        result = process_record(self.conn, rec)
        self.assertEqual(result["status"], "unique")
        self.assertEqual(count_rows(self.conn), 2)

    def test_exact_duplicate_is_blocked(self):
        result = process_record(self.conn, dict(BASE))
        self.assertEqual(result["status"], "redundant")
        self.assertEqual(count_rows(self.conn), 1)

    def test_formatting_differences_still_detected(self):
        rec = {"name": "  rahul   SHARMA ", "email": "RAHUL@MAIL.COM", "phone": "+91 98765-43210", "city": "Delhi"}
        result = process_record(self.conn, rec)
        self.assertEqual(result["status"], "redundant")
        self.assertEqual(count_rows(self.conn), 1)

    def test_same_email_is_blocked(self):
        rec = {"name": "Rahul S", "email": "rahul@mail.com", "phone": "9000000001", "city": "Delhi"}
        result = process_record(self.conn, rec)
        self.assertEqual(result["status"], "redundant")

    def test_same_name_different_contact_is_false_positive(self):
        rec = {"name": "Rahul Sharma", "email": "rahul.s@mail.com", "phone": "9123456780", "city": "Pune"}
        result = process_record(self.conn, rec)
        self.assertEqual(result["status"], "false_positive")
        self.assertTrue(result["added"])
        self.assertEqual(count_rows(self.conn), 2)

    def test_shared_phone_different_name_is_false_positive(self):
        rec = {"name": "Amit Kumar", "email": "amit@mail.com", "phone": "9876543210", "city": "Delhi"}
        result = process_record(self.conn, rec)
        self.assertEqual(result["status"], "false_positive")

    def test_invalid_record_is_rejected(self):
        rec = {"name": "A", "email": "bad", "phone": "1", "city": ""}
        result = process_record(self.conn, rec)
        self.assertEqual(result["status"], "invalid")
        self.assertEqual(count_rows(self.conn), 1)

    def test_every_decision_is_logged(self):
        process_record(self.conn, dict(BASE))
        logged = self.conn.execute("SELECT COUNT(*) FROM review_log").fetchone()[0]
        self.assertEqual(logged, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)