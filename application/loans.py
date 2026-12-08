from datetime import date, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from . import db, queries
from .catalog import search_pattern
from .validators import ValidationError, date_value, positive_int

bp = Blueprint("loans", __name__, url_prefix="/loans")

STATUS = {
    "active": "l.is_returned = FALSE AND l.due_date >= CURRENT_DATE",
    "overdue": "l.is_returned = FALSE AND l.due_date < CURRENT_DATE",
    "returned": "l.is_returned = TRUE",
}


@bp.get("")
def listing():
    status = request.args.get("status", "")
    q = request.args.get("q", "").strip()[:255]
    where = []
    parameters = []
    if status:
        if status not in STATUS:
            abort(400, description="Choose a supported loan status.")
        where.append(STATUS[status])
    if q:
        where.append("CONCAT_WS(' ', b.title, bc.barcode, m.first_name, m.last_name) LIKE %s ESCAPE '!'")
        parameters.append(search_pattern(q))
    sql = queries.LOANS + (" WHERE " + " AND ".join(where) if where else "")
    rows = db.select(sql + " ORDER BY l.borrow_date DESC, l.loan_id DESC", tuple(parameters))
    return render_template("loans.html", section="loans", rows=rows, status=status, q=q)


def checkout_loan(form):
    member_id = positive_int(form.get("member_id"), "Member")
    copy_id = positive_int(form.get("copy_id"), "Copy")
    borrow = date_value(form.get("borrow_date"), "Borrow date")
    due = date_value(form.get("due_date"), "Due date")
    if borrow > date.today() or due < borrow:
        raise ValidationError("Borrow date must be today or earlier, and due date must be on or after it.")

    with db.transaction():
        # Every circulation mutation locks the physical copy before inspecting loans.
        if not db.one("SELECT copy_id FROM BookCopies WHERE copy_id = %s FOR UPDATE", (copy_id,)):
            raise ValidationError("Select an existing physical copy.")
        member = db.one("SELECT join_date FROM Members WHERE member_id = %s FOR SHARE", (member_id,))
        if member is None:
            raise ValidationError("Select an existing member.")
        if borrow < member["join_date"]:
            raise ValidationError("Borrow date cannot be before the member's join date.")
        if db.one("SELECT loan_id FROM Loans WHERE copy_id = %s AND is_returned = FALSE LIMIT 1", (copy_id,)):
            raise ValidationError("This copy is currently checked out.")
        db.execute("INSERT INTO Loans (copy_id, member_id, borrow_date, due_date) VALUES (%s, %s, %s, %s)",
                   (copy_id, member_id, borrow, due))


@bp.route("/checkout", methods=["GET", "POST"])
def checkout():
    today = date.today()
    values = {"borrow_date": today, "due_date": today + timedelta(days=14)}
    status = 200
    if request.method == "POST":
        values = request.form
        try:
            checkout_loan(values)
        except ValidationError as error:
            flash(str(error), "danger")
            status = 400
        else:
            flash("Book checked out successfully.", "success")
            return redirect(url_for(".listing"))
    members = db.select("""SELECT member_id AS id, CONCAT_WS(' ', first_name, last_name, email) AS label
                           FROM Members ORDER BY last_name, first_name""")
    copies = db.select("""SELECT bc.copy_id AS id, CONCAT(b.title, ' · ', bc.barcode) AS label
                          FROM BookCopies bc JOIN Books b ON b.book_id = bc.book_id
                          WHERE NOT EXISTS (SELECT 1 FROM Loans l
                                            WHERE l.copy_id = bc.copy_id AND l.is_returned = FALSE)
                          ORDER BY b.title, bc.barcode""")
    return render_template("checkout.html", section="loans", members=members, copies=copies, values=values), status


@bp.get("/<int(min=1,max=2147483647):loan_id>/confirm-correction")
def confirm_correction(loan_id):
    loan = db.one("SELECT is_returned FROM Loans WHERE loan_id = %s", (loan_id,))
    if loan is None:
        abort(404)
    if loan["is_returned"]:
        flash("A returned loan is part of borrowing history.", "danger")
        return redirect(url_for(".listing"))
    return render_template("confirm.html", section="loans", title="Correct erroneous loan?",
                           message=f"Delete active loan #{loan_id} permanently?",
                           button="Delete erroneous loan",
                           action=url_for(".change", loan_id=loan_id, action="correct"),
                           cancel=url_for(".listing"))


@bp.post("/<int(min=1,max=2147483647):loan_id>/<action>")
def change(loan_id, action):
    if action not in {"return", "extend", "reschedule", "correct"}:
        abort(404)
    try:
        with db.transaction():
            reference = db.one("SELECT copy_id FROM Loans WHERE loan_id = %s", (loan_id,))
            if reference is None:
                abort(404)
            if not db.one("SELECT copy_id FROM BookCopies WHERE copy_id = %s FOR UPDATE",
                          (reference["copy_id"],)):
                abort(404)
            loan = db.one("SELECT * FROM Loans WHERE loan_id = %s FOR UPDATE", (loan_id,))
            if loan is None:
                abort(404)
            if loan["is_returned"]:
                raise ValidationError("This loan has already been returned.")
            if action == "return":
                db.execute("UPDATE Loans SET is_returned = TRUE WHERE loan_id = %s", (loan_id,))
                message = "Copy returned successfully."
            elif action == "correct":
                db.execute("DELETE FROM Loans WHERE loan_id = %s", (loan_id,))
                message = "Erroneous loan deleted."
            else:
                try:
                    due = (loan["due_date"] + timedelta(days=7) if action == "extend"
                           else date_value(request.form.get("due_date"), "Due date"))
                except OverflowError:
                    raise ValidationError("This due date cannot be extended by seven days.") from None
                if due < loan["borrow_date"]:
                    raise ValidationError("Due date cannot be before borrow date.")
                db.execute("UPDATE Loans SET due_date = %s WHERE loan_id = %s", (due, loan_id))
                message = "Loan due date updated."
    except ValidationError as error:
        flash(str(error), "danger")
    else:
        flash(message, "success")
    return redirect(url_for(".listing"))
