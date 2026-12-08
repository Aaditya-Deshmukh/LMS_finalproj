from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from .db import IntegrityError

from . import db, queries
from .validators import ValidationError, date_value, email, isbn, phone, positive_int, required

bp = Blueprint("catalog", __name__)


NAME = (("first_name", "First name", 100), ("last_name", "Last name", 100))

# These identifiers and SQL fragments come from this file, never from a form.
SECTIONS = {
    "authors": {
        "table": "Authors",
        "key": "author_id",
        "label": "Author",
        "fields": NAME + (("nationality", "Nationality", 100),),
        "listing": """SELECT a.*, (SELECT COUNT(*) FROM BookAuthors ba
                         WHERE ba.author_id = a.author_id) AS books FROM Authors a""",
        "search": "CONCAT_WS(' ', a.first_name, a.last_name, a.nationality)",
        "columns": ("first_name", "last_name", "nationality", "books"),
        "order": "a.last_name, a.first_name, a.author_id",
        "restricted": "This author cannot be deleted because they are associated with existing books.",
    },
    "categories": {
        "table": "Categories",
        "key": "category_id",
        "label": "Category",
        "fields": (("category_name", "Category name", 100), ("description", "Description", 255)),
        "listing": """SELECT c.*, (SELECT COUNT(*) FROM Books b
                         WHERE b.category_id = c.category_id) AS books FROM Categories c""",
        "search": "CONCAT_WS(' ', c.category_name, c.description)",
        "columns": ("category_name", "description", "books"),
        "order": "c.category_name",
        "duplicate": "A category with this name already exists.",
        "restricted": "This category cannot be deleted because books reference it.",
    },
    "books": {
        "table": "Books",
        "key": "book_id",
        "label": "Book",
        "fields": (("title", "Title", 255), ("isbn", "ISBN", 13), ("category_id", "Category", 0),
         ("publication_year", "Publication year", 10), ("publisher", "Publisher", 150)),
        "listing": queries.BOOKS,
        "search": "CONCAT_WS(' ', b.title, b.isbn, a.authors)",
        "columns": ("book_id", "title", "authors", "isbn", "category_name", "publication_year",
         "publisher", "total", "available"),
        "order": "b.title, b.book_id",
        "duplicate": "A book with this ISBN already exists.",
        "restricted": "This book cannot be deleted because physical copies exist.",
    },
    "inventory": {
        "table": "BookCopies",
        "key": "copy_id",
        "label": "Copy",
        "fields": (("book_id", "Book", 0), ("barcode", "Barcode", 50)),
        "listing": queries.COPIES,
        "search": "CONCAT_WS(' ', b.title, bc.barcode)",
        "columns": ("copy_id", "barcode", "title", "isbn", "status", "borrower", "due_date"),
        "order": "b.title, bc.barcode",
        "duplicate": "A copy with this barcode already exists.",
        "restricted": "This copy cannot be deleted because it has borrowing history.",
    },
    "members": {
        "table": "Members",
        "key": "member_id",
        "label": "Member",
        "fields": NAME + (("email", "Email", 150), ("phone", "Phone", 20), ("join_date", "Join date", 10)),
        "listing": """SELECT m.*, (SELECT COUNT(*) FROM Loans l WHERE l.member_id = m.member_id
                         AND l.is_returned = FALSE) AS active_loans FROM Members m""",
        "search": "CONCAT_WS(' ', m.first_name, m.last_name, m.email)",
        "columns": ("member_id", "first_name", "last_name", "email", "phone", "join_date", "active_loans"),
        "order": "m.last_name, m.first_name, m.member_id",
        "duplicate": "A member with this email already exists.",
        "restricted": "This member cannot be deleted because they have borrowing history.",
    },
}

BOOK_SORT = {"title": "b.title, b.book_id", "year": "b.publication_year DESC, b.title, b.book_id"}


def resource(section):
    if section not in SECTIONS:
        abort(404)
    return SECTIONS[section]


def existing(spec, record_id, lock=False):
    sql = f"SELECT * FROM {spec['table']} WHERE {spec['key']} = %s"
    record = db.one(sql + (" FOR UPDATE" if lock else ""), (record_id,))
    if record is None:
        abort(404)
    return record


def options(section, include_authors=False):
    if section == "books":
        choices = {
            "category_id": db.select("SELECT category_id AS id, category_name AS label FROM Categories ORDER BY category_name"),
        }
        if include_authors:
            choices["author_ids"] = db.select("""
                SELECT author_id AS id, CONCAT_WS(' ', first_name, last_name) AS label
                FROM Authors ORDER BY last_name, first_name
            """)
        return choices
    if section == "inventory":
        return {"book_id": db.select("SELECT book_id AS id, CONCAT(title, ' · ', isbn) AS label FROM Books ORDER BY title")}
    return {}


def search_pattern(value):
    # Treat wildcard characters as literal text while keeping LIKE parameterized.
    return "%" + value.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "%"


@bp.get("/<section>")
def listing(section):
    spec = resource(section)
    q = request.args.get("q", "").strip()[:255]
    where = []
    params = []
    if q:
        where.append(f"{spec['search']} LIKE %s ESCAPE '!'")
        params.append(search_pattern(q))

    sort = spec["order"]
    availability = request.args.get("availability", "")
    if section == "books":
        sort = BOOK_SORT.get(request.args.get("sort", "title"))
        if sort is None:
            abort(400, description="Choose a supported book sort order.")
        if availability == "available":
            where.append("COALESCE(i.available, 0) > 0")
        elif availability == "unavailable":
            where.append("COALESCE(i.available, 0) = 0")
    if section == "inventory":
        if availability == "available":
            where.append("l.loan_id IS NULL")
        elif availability == "borrowed":
            where.append("l.loan_id IS NOT NULL")

    filters = options(section)
    for field, expression in (("category_id", "b.category_id"), ("book_id", "bc.book_id")):
        value = request.args.get(field, "")
        if value and field in filters:
            try:
                params.append(positive_int(value, field))
            except ValidationError as error:
                abort(400, description=str(error))
            where.append(f"{expression} = %s")

    sql = spec["listing"] + (" WHERE " + " AND ".join(where) if where else "")
    rows = db.select(sql + f" ORDER BY {sort}", tuple(params))
    return render_template("catalog_list.html", section=section, spec=spec,
                           rows=rows, q=q, filters=filters)


def validate(section, form):
    spec = resource(section)
    values = {}
    for name, label, limit in spec["fields"]:
        if not limit or name == "publication_year":
            values[name] = positive_int(form.get(name), label)
        else:
            values[name] = required(form, name, label, limit)
    if section == "books":
        values["isbn"] = isbn(values["isbn"])
    if section == "members":
        values["email"] = email(values["email"])
        values["phone"] = phone(values["phone"])
        values["join_date"] = date_value(values["join_date"], "Join date")
        if values["join_date"] > date.today():
            raise ValidationError("Join date cannot be in the future.")
    return values


def save(section, record_id, form):
    spec = resource(section)
    values = validate(section, form)
    author_ids = []
    if section == "books":
        for value in form.getlist("author_ids"):
            author_id = positive_int(value, "Author")
            if author_id not in author_ids:
                author_ids.append(author_id)
        if not author_ids:
            raise ValidationError("Select at least one author.")

    with db.transaction():
        previous = existing(spec, record_id, lock=True) if record_id is not None else None
        if section == "books":
            if not db.one("SELECT category_id FROM Categories WHERE category_id = %s",
                          (values["category_id"],)):
                raise ValidationError("Select an existing category.")
            for author_id in author_ids:
                if not db.one("SELECT author_id FROM Authors WHERE author_id = %s", (author_id,)):
                    raise ValidationError("Select existing authors.")
        if section == "inventory":
            if not db.one("SELECT book_id FROM Books WHERE book_id = %s", (values["book_id"],)):
                raise ValidationError("Select an existing book.")
            if previous and previous["book_id"] != values["book_id"] and db.one(
                "SELECT loan_id FROM Loans WHERE copy_id = %s LIMIT 1", (record_id,)
            ):
                raise ValidationError("A copy with borrowing history cannot be moved to another book.")
        if section == "members" and previous and db.one(
            "SELECT loan_id FROM Loans WHERE member_id = %s AND borrow_date < %s LIMIT 1",
            (record_id, values["join_date"]),
        ):
            raise ValidationError("Join date cannot be later than this member's first borrowing date.")

        if previous is None:
            record_id = db.execute(queries.INSERT_RECORD[section], values)
        else:
            values["record_id"] = record_id
            db.execute(queries.UPDATE_RECORD[section], values)
        if section == "books":
            if previous is not None:
                db.execute("DELETE FROM BookAuthors WHERE book_id = %s", (record_id,))
            for author_id in author_ids:
                db.execute("INSERT INTO BookAuthors (book_id, author_id) VALUES (%s, %s)",
                           (record_id, author_id))


@bp.route("/<section>/new", methods=["GET", "POST"])
@bp.route("/<section>/<int(min=1,max=2147483647):record_id>/edit", methods=["GET", "POST"])
def form(section, record_id=None):
    spec = resource(section)
    editing = record_id is not None
    values = existing(spec, record_id) if editing else {}
    selected = set()
    status = 200
    if request.method == "POST":
        try:
            save(section, record_id, request.form)
        except ValidationError as error:
            flash(str(error), "danger")
            status = 400
        except IntegrityError as error:
            if error.errno == 1062:
                flash(spec.get("duplicate", "This record already exists."), "danger")
            elif error.errno == 1452:
                flash("A selected record no longer exists. Refresh the form and try again.", "danger")
            else:
                raise
            status = 409
        else:
            flash(f"{spec['label']} {'updated' if editing else 'added'} successfully.", "success")
            return redirect(url_for(".listing", section=section))
        values = request.form
        selected = set(request.form.getlist("author_ids"))
    elif section == "books" and editing:
        selected = {str(row["author_id"]) for row in db.select(
            "SELECT author_id FROM BookAuthors WHERE book_id = %s", (record_id,)
        )}
    elif section == "members" and not editing:
        values = {"join_date": date.today()}

    return render_template("catalog_form.html", section=section, spec=spec, values=values,
                           choices=options(section, include_authors=True), selected=selected, editing=editing), status


@bp.get("/<section>/<int(min=1,max=2147483647):record_id>/confirm-delete")
def confirm_delete(section, record_id):
    spec = resource(section)
    existing(spec, record_id)
    return render_template("confirm.html", section=section, title=f"Delete {spec['label'].lower()}?",
                           message=f"Delete {spec['label'].lower()} #{record_id} permanently?",
                           button="Delete",
                           action=url_for(".delete", section=section, record_id=record_id),
                           cancel=url_for(".listing", section=section))


@bp.post("/<section>/<int(min=1,max=2147483647):record_id>/delete")
def delete(section, record_id):
    spec = resource(section)
    try:
        with db.transaction():
            existing(spec, record_id, lock=True)
            db.execute(f"DELETE FROM {spec['table']} WHERE {spec['key']} = %s", (record_id,))
    except IntegrityError as error:
        if error.errno != 1451:
            raise
        flash(spec["restricted"], "danger")
    else:
        flash(f"{spec['label']} deleted successfully.", "success")
    return redirect(url_for(".listing", section=section))


@bp.get("/<section>/<int(min=1,max=2147483647):record_id>")
def detail(section, record_id):
    if section not in {"books", "members"}:
        abort(404)
    spec = resource(section)
    if section == "books":
        record = db.one(queries.BOOKS + " WHERE b.book_id = %s", (record_id,))
        copies = db.select(queries.COPIES + " WHERE bc.book_id = %s ORDER BY bc.barcode", (record_id,))
        predicate = "bc.book_id"
    else:
        record = existing(spec, record_id)
        copies = []
        predicate = "l.member_id"
    if record is None:
        abort(404)
    history = db.select(queries.LOANS + f" WHERE {predicate} = %s ORDER BY l.borrow_date DESC, l.loan_id DESC",
                        (record_id,))
    return render_template("detail.html", section=section, record=record, copies=copies, history=history)
