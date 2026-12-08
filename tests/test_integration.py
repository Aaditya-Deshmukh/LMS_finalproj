import os
import unittest
from datetime import date, timedelta
from uuid import uuid4

from application import create_app, db
from config import settings


@unittest.skipUnless(os.getenv("RUN_MYSQL_TESTS") == "1", "Requires a separate MySQL test database")
class MySQLTests(unittest.TestCase):
    def setUp(self):
        mysql = settings()["MYSQL"]
        test_database = os.getenv("TEST_DB_NAME", "")
        if not test_database.lower().endswith("_test") or test_database.lower() == mysql["database"].lower():
            self.fail("Use a separate database with a name ending in _test.")

        mysql["database"] = test_database
        mysql["user"] = os.getenv("TEST_DB_USER", mysql["user"])
        mysql["password"] = os.getenv("TEST_DB_PASSWORD", mysql["password"])
        self.app = create_app({"TESTING": True, "SECRET_KEY": "test-key", "MYSQL": mysql})
        self.client = self.app.test_client()
        with self.client.session_transaction() as session:
            session["_csrf"] = "test-token"

    def post(self, path, fields=None):
        data = dict(fields or {})
        data["_csrf"] = "test-token"
        return self.client.post(path, data=data)

    def test_seeded_tables(self):
        tables = ["Authors", "Categories", "Books", "BookAuthors", "BookCopies", "Members", "Loans"]
        with self.app.app_context():
            for table in tables:
                count = db.one(f"SELECT COUNT(*) AS total FROM {table}")
                self.assertGreaterEqual(count["total"], 15)
            nullable = db.select("""
                SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE() AND IS_NULLABLE = 'YES'
            """)
            self.assertEqual(nullable, [])

    def test_author_crud(self):
        last_name = "Test-" + uuid4().hex
        author = {"first_name": "Ada", "last_name": last_name, "nationality": "Canadian"}
        self.assertEqual(self.post("/authors/new", author).status_code, 302)
        with self.app.app_context():
            row = db.one("SELECT author_id FROM Authors WHERE last_name = %s", (last_name,))
            self.assertIsNotNone(row)
            author_id = row["author_id"]

        try:
            path = f"/authors/{author_id}"
            author["first_name"] = "Grace"
            self.assertEqual(self.post(path + "/edit", author).status_code, 302)
            with self.app.app_context():
                row = db.one("SELECT first_name FROM Authors WHERE author_id = %s", (author_id,))
                self.assertEqual(row["first_name"], "Grace")
            self.assertEqual(self.post(path + "/delete").status_code, 302)
            with self.app.app_context():
                self.assertIsNone(db.one("SELECT author_id FROM Authors WHERE author_id = %s", (author_id,)))
        finally:
            with self.app.app_context():
                db.execute("DELETE FROM Authors WHERE author_id = %s", (author_id,))

    def test_checkout_and_return(self):
        today = date.today()
        with self.app.app_context():
            book = db.one("SELECT book_id FROM Books ORDER BY book_id LIMIT 1")
            member = db.one("SELECT member_id FROM Members WHERE join_date <= %s LIMIT 1", (today,))
            self.assertIsNotNone(book, "Seed the test database first.")
            self.assertIsNotNone(member, "Seed the test database first.")
            copy_id = db.execute(
                "INSERT INTO BookCopies (book_id, barcode) VALUES (%s, %s)",
                (book["book_id"], "TEST-" + uuid4().hex),
            )

        try:
            fields = {
                "copy_id": copy_id,
                "member_id": member["member_id"],
                "borrow_date": today.isoformat(),
                "due_date": (today + timedelta(days=14)).isoformat(),
            }
            self.assertEqual(self.post("/loans/checkout", fields).status_code, 302)
            self.assertEqual(self.post("/loans/checkout", fields).status_code, 400)
            with self.app.app_context():
                loan = db.one("SELECT loan_id FROM Loans WHERE copy_id = %s", (copy_id,))
                self.assertIsNotNone(loan)

            self.assertEqual(self.post(f"/loans/{loan['loan_id']}/return").status_code, 302)
            with self.app.app_context():
                active = db.one(
                    "SELECT loan_id FROM Loans WHERE copy_id = %s AND is_returned = FALSE",
                    (copy_id,),
                )
                self.assertIsNone(active)
        finally:
            with self.app.app_context(), db.transaction():
                db.execute("DELETE FROM Loans WHERE copy_id = %s", (copy_id,))
                db.execute("DELETE FROM BookCopies WHERE copy_id = %s", (copy_id,))
