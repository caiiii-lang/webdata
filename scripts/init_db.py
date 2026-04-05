import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config import SQL_DIR, load_settings
from webapp.db import execute_sql_file


def main():
    settings = load_settings()
    if settings.database_backend == "csv":
        print("CSV backend does not require SQL initialization.")
        return
    sql_name = "mysql_schema.sql" if settings.database_backend == "mysql" else "sqlite_schema.sql"
    execute_sql_file(settings, SQL_DIR / sql_name)
    print(f"Database initialized with {sql_name}.")


if __name__ == "__main__":
    main()
