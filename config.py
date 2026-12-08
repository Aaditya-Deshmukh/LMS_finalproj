import os

from dotenv import load_dotenv


def settings():
    load_dotenv()
    try:
        port = int(os.getenv("DB_PORT", "3306"))
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        raise RuntimeError("Set DB_PORT to a port number from 1 to 65535.") from None
    return {
        "SECRET_KEY": os.getenv("SECRET_KEY"),
        "DEBUG": os.getenv("FLASK_DEBUG") == "1",
        "MYSQL": {
            "host": os.getenv("DB_HOST", "localhost"),
            "port": port,
            "user": os.getenv("DB_USER", "root"),
            "password": os.getenv("DB_PASSWORD", ""),
            "database": os.getenv("DB_NAME", "library_management"),
            "connection_timeout": 5,
        },
    }
