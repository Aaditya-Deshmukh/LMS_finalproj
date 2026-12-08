from flask import Blueprint, render_template

from . import db, queries

bp = Blueprint("dashboard", __name__)


@bp.get("/")
def index():
    totals = db.one("""
        SELECT (SELECT COUNT(*) FROM Books) AS titles,
               (SELECT COUNT(*) FROM BookCopies) AS copies,
               (SELECT COUNT(*) FROM Members) AS members,
               (SELECT COUNT(*) FROM BookCopies)
                   - COUNT(DISTINCT CASE WHEN NOT is_returned THEN copy_id END) AS available,
               COUNT(DISTINCT CASE WHEN NOT is_returned THEN copy_id END) AS borrowed,
               COUNT(CASE WHEN NOT is_returned THEN 1 END) AS active,
               COUNT(CASE WHEN NOT is_returned AND due_date < CURRENT_DATE THEN 1 END) AS overdue,
               COUNT(CASE WHEN is_returned THEN 1 END) AS returned
        FROM Loans
    """)
    categories = db.select("""SELECT c.category_name, COUNT(b.book_id) AS total
                              FROM Categories c LEFT JOIN Books b ON b.category_id = c.category_id
                              GROUP BY c.category_id, c.category_name ORDER BY total DESC, c.category_name""")
    popular = db.select("""SELECT b.title, COUNT(l.loan_id) AS total
                           FROM Books b JOIN BookCopies bc ON bc.book_id = b.book_id
                           JOIN Loans l ON l.copy_id = bc.copy_id
                           GROUP BY b.book_id, b.title ORDER BY total DESC, b.title LIMIT 5""")
    recent = db.select(queries.LOANS + " ORDER BY l.borrow_date DESC, l.loan_id DESC LIMIT 6")
    overdue = db.select(queries.LOANS + """ WHERE NOT l.is_returned AND l.due_date < CURRENT_DATE
                                          ORDER BY l.due_date, l.loan_id LIMIT 6""")
    return render_template("dashboard.html", section="dashboard", totals=totals, categories=categories,
                           popular=popular, recent=recent, overdue=overdue)
