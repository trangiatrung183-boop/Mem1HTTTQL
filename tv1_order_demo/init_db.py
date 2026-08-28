import sqlite3

from database import DATABASE_PATH, INSTANCE_DIR, get_connection, load_sql


def initialize_database() -> None:
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    connection = get_connection()
    try:
        connection.executescript(load_sql("schema_demo.sql"))
        connection.executescript(load_sql("seed_demo.sql"))
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print(f"Database demo da san sang tai: {DATABASE_PATH}")
