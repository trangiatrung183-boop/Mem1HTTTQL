from pathlib import Path
import sqlite3


BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
DATABASE_PATH = INSTANCE_DIR / "wholesale_demo.db"
SQL_DIR = BASE_DIR / "sql"


def load_sql(filename: str) -> str:
    """Đọc câu lệnh SQL từ thư mục sql, không nhận đường dẫn tùy ý."""
    sql_path = (SQL_DIR / filename).resolve()
    if sql_path.parent != SQL_DIR.resolve():
        raise ValueError("Tên tệp SQL không hợp lệ.")
    return sql_path.read_text(encoding="utf-8")


def get_connection() -> sqlite3.Connection:
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, isolation_level=None)
    connection.row_factory = sqlite3.Row
    connection.execute(load_sql("enable_foreign_keys.sql"))
    return connection
