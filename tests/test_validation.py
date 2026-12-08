import unittest
from datetime import date

from application import create_app
from application.validators import ValidationError, date_value, positive_int


class BasicTests(unittest.TestCase):
    def setUp(self):
        app = create_app({"TESTING": True, "SECRET_KEY": "test-key"})
        self.client = app.test_client()

    def test_invalid_book_id(self):
        with self.assertRaises(ValidationError):
            positive_int("-1", "Book ID")

    def test_valid_and_invalid_dates(self):
        self.assertEqual(date_value("2024-02-29", "Date"), date(2024, 2, 29))
        with self.assertRaises(ValidationError):
            date_value("2025-02-29", "Date")

    def test_author_form_opens(self):
        response = self.client.get("/authors/new")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"First name", response.data)

    def test_post_requires_csrf_token(self):
        self.assertEqual(self.client.post("/authors/new").status_code, 400)

    def test_get_cannot_delete(self):
        self.assertEqual(self.client.get("/authors/1/delete").status_code, 405)
