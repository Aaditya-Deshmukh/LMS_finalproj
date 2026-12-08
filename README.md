# Library Management System

Library Desk is a web app for a small library. Staff can manage books and members. They can check out copies, return them and see which loans are overdue.

## How it works

The browser shows HTML pages made with Jinja2. The pages use Bootstrap and a small amount of CSS and JavaScript. Flask handles forms. The Java code in `jdbc/LibraryJdbc.java` runs all database queries through JDBC and MySQL Connector/J. MySQL stores the data in seven tables. The app uses MySQL 8.0.16 or newer.

The dashboard shows library totals. The catalog supports search and sorting. Each book can have more than one author. The inventory page shows available copies. Book and member pages show borrowing history.

| File or folder | Purpose |
| --- | --- |
| `app.py` | Flask entry point |
| `config.py` and `.env.example` | Local database and Flask settings |
| `application/` | Flask routes and SQL |
| `templates/` and `static/` | Web pages and styles |
| `database/` | Table definitions, sample rows and SQL checks |
| `jdbc/` | Java database code and the JDBC driver |
| `tests/` | Python tests |
| `documentation/` | Database design and test results |

## Local configuration

The project uses a local `.env` file for the MySQL login and Flask secret key. The default database name is `library_management`. Flask starts with `python app.py` and serves the app at `http://127.0.0.1:5000`.

The schema script creates the database and its tables. The seed script adds 15 fictional records to each table in an empty database. It uses the demo member email `demo.member01@example.com` to detect an earlier seed. The verification script reports the row counts and checks the database rules.

## Installation and setup

### 1. Install the Python packages

The project requires Python 3.10 or newer, JDK 17 or newer and MySQL Server 8.0.16 or newer. MySQL Workbench is optional. From the project folder in PowerShell, create a virtual environment and install the packages listed in `requirements.txt`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The virtual environment also works through `.\.venv\Scripts\python.exe` if PowerShell blocks activation.

### 2. Configure the database connection

The setup uses `.env.example` as the template for a local `.env` file. Python generates the Flask secret key.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -c "import secrets; print(secrets.token_hex(32))"
```

`DB_USER` and `DB_PASSWORD` hold the MySQL login. The defaults are `DB_HOST=localhost`, `DB_PORT=3306` and `DB_NAME=library_management`. `SECRET_KEY` holds the value generated for Flask. Git ignores the local `.env` file. The project uses relative paths.

### 3. Create and fill the database

The setup account needs permission to create the database and tables. The seed script also needs permission to create, run and drop its stored procedure and to read and insert rows. The app account needs `SELECT`, `INSERT`, `UPDATE` and `DELETE` on `library_management`.

The scripts run in the order shown below. In MySQL Workbench, each script runs in a SQL tab. At the MySQL command prompt, the `source` paths are relative to the project folder.

```sql
source database/create_schema.sql
source database/initialize_data.sql
source database/verify.sql
```

A fresh database should show seven tables with 15 rows each and zero nullable columns.

### 4. Compile the Java database code and start the app

The JDBC driver is in `jdbc/lib/`. From the project folder in PowerShell:

```powershell
New-Item -ItemType Directory -Path jdbc/build -Force | Out-Null
javac --release 17 -encoding UTF-8 -d jdbc/build jdbc/LibraryJdbc.java
python app.py
```

The app is available at [http://127.0.0.1:5000](http://127.0.0.1:5000).

## Tests

All eight tests passed with the JDBC version. The three MySQL tests cover the sample tables, author changes, and checkout and return.

[Architecture](documentation/architecture.md) · [Database schema](documentation/database_schema.md) · [BCNF](documentation/normalization.md) · [Functional requirements](documentation/functional_requirements.md) · [Test results](documentation/testing.md)
