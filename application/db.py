"""Pass SQL and parameters to the Java JDBC code."""

import base64
import os
import re
import subprocess
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from pathlib import Path
from queue import Empty, Full

from flask import current_app, g

JDBC = Path(__file__).resolve().parents[1] / "jdbc"
DRIVER = JDBC / "lib" / "mysql-connector-j-8.4.0.jar"
BUILD = JDBC / "build"
PLACEHOLDER = re.compile(r"%\((\w+)\)s|%s")


class Error(Exception):
    def __init__(self, errno):
        super().__init__(f"JDBC error {errno}")
        self.errno = errno


class InterfaceError(Error):
    pass


class IntegrityError(Error):
    pass


def encode(value):
    return base64.b64encode(value.encode("utf-8")).decode("ascii")


def decode(value):
    return base64.b64decode(value).decode("utf-8")


def pack(value):
    if value is None:
        return "N"
    if isinstance(value, int):
        return f"I{int(value)}"
    if isinstance(value, date):
        return "D" + value.isoformat()
    return "S" + encode(value)


def unpack(field):
    kind, value = field[0], field[1:]
    if kind == "N":
        return None
    if kind == "I":
        return int(value)
    if kind == "M":
        return Decimal(value)
    if kind == "D":
        return date.fromisoformat(value)
    return decode(value)


def connection():
    if "jdbc" not in g:
        idle = current_app.extensions["jdbc_idle"]
        try:
            process = idle.get_nowait()
        except Empty:
            process = None
        if process is not None and process.poll() is None:
            g.jdbc = process
            return process
        if process is not None:
            stop(process)
        settings = current_app.config["MYSQL"]
        if not DRIVER.is_file() or not (BUILD / "LibraryJdbc.class").is_file():
            raise InterfaceError(2000)
        env = os.environ.copy()
        for key in ("host", "port", "database", "user", "password"):
            env["LIBRARY_JDBC_" + key.upper()] = str(settings[key])
        try:
            g.jdbc = subprocess.Popen(
                ["java", "-cp", os.pathsep.join([str(BUILD), str(DRIVER)]), "LibraryJdbc"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                text=True, encoding="ascii", env=env,
            )
        except OSError as error:
            raise InterfaceError(2000) from error
        try:
            read_reply(g.jdbc)
        except Error:
            stop(g.pop("jdbc"))
            raise
    return g.jdbc


def close(error=None):
    process = g.pop("jdbc", None)
    if process is None:
        return
    if error is None and process.poll() is None:
        # Reuse one idle JDBC process between requests. A request uses it exclusively.
        try:
            current_app.extensions["jdbc_idle"].put_nowait(process)
            return
        except Full:
            pass
    stop(process)


def stop(process):
    try:
        process.stdin.close()
    except OSError:
        pass
    try:
        process.wait(timeout=2)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
    finally:
        process.stdout.close()


def close_idle(idle):
    try:
        process = idle.get_nowait()
    except Empty:
        return
    stop(process)


def read_reply(process):
    reply = process.stdout.readline()
    if not reply:
        raise InterfaceError(2006)
    fields = reply.rstrip("\r\n").split("\t")
    if fields[0] == "ERROR":
        code, state = int(fields[1]), fields[2]
        if state.startswith("23"):
            raise IntegrityError(code)
        if state.startswith("08"):
            raise InterfaceError(code)
        raise Error(code)
    return fields


def request(command, fields=()):
    process = connection()
    try:
        process.stdin.write("\t".join([command, *fields]) + "\n")
        process.stdin.flush()
    except OSError as error:
        stop(g.pop("jdbc"))
        raise InterfaceError(2006) from error
    try:
        return process, read_reply(process)
    except InterfaceError:
        stop(g.pop("jdbc"))
        raise


def sql_fields(sql, parameters):
    # JDBC uses question marks. The values still travel separately.
    if isinstance(parameters, dict):
        names = PLACEHOLDER.findall(sql)
        parameters = [parameters[name] for name in names]
    return [encode(PLACEHOLDER.sub("?", sql)), *[pack(value) for value in parameters]]


@contextmanager
def transaction():
    request("BEGIN")
    try:
        yield
        request("COMMIT")
    except Exception:
        try:
            request("ROLLBACK")
        except Error as error:
            current_app.logger.warning("JDBC rollback failed (code %s)", error.errno)
            close(error)
        raise


def select(sql, parameters=()):
    process, header = request("SELECT", sql_fields(sql, parameters))
    columns = [decode(field) for field in header[1:]]
    result = []
    while True:
        fields = read_reply(process)
        if fields == ["END"]:
            return result
        result.append(dict(zip(columns, map(unpack, fields))))


def one(sql, parameters=()):
    rows = select(sql, parameters)
    return rows[0] if rows else None


def execute(sql, parameters=()):
    _, result = request("WRITE", sql_fields(sql, parameters))
    return int(result[1])
