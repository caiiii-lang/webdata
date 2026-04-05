from dataclasses import dataclass
from pathlib import Path
import os


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SQL_DIR = BASE_DIR / "sql"


DEFAULT_USER_AGENTS = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:124.0) Gecko/20100101 "
    "Firefox/124.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.0 Safari/605.1.15",
)


def _resolve_path(raw_value: str, default_path: Path) -> Path:
    candidate = Path(raw_value) if raw_value else default_path
    if candidate.is_absolute():
        return candidate
    return BASE_DIR / candidate


@dataclass(frozen=True)
class Settings:
    app_title: str
    secret_key: str
    database_backend: str
    sqlite_path: Path
    csv_data_path: Path
    mysql_host: str
    mysql_port: int
    mysql_user: str
    mysql_password: str
    mysql_database: str
    sample_csv_path: Path
    request_timeout: int
    retry_total: int
    crawl_delay_min: float
    crawl_delay_max: float
    bilibili_cookie: str
    user_agents: tuple


def load_settings() -> Settings:
    return Settings(
        app_title=os.getenv("APP_TITLE", "WEB数据管理实验平台"),
        secret_key=os.getenv("FLASK_SECRET_KEY", "webdata-lab-secret"),
        database_backend=os.getenv("DATABASE_BACKEND", "csv").lower(),
        sqlite_path=_resolve_path(
            os.getenv("SQLITE_PATH", "data/webdata_lab.db"),
            DATA_DIR / "webdata_lab.db",
        ),
        csv_data_path=_resolve_path(
            os.getenv("CSV_DATA_PATH", "data/runtime_videos.csv"),
            DATA_DIR / "runtime_videos.csv",
        ),
        mysql_host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        mysql_port=int(os.getenv("MYSQL_PORT", "3306")),
        mysql_user=os.getenv("MYSQL_USER", "root"),
        mysql_password=os.getenv("MYSQL_PASSWORD", "123456"),
        mysql_database=os.getenv("MYSQL_DATABASE", "webdata_lab"),
        sample_csv_path=_resolve_path(
            os.getenv("SAMPLE_CSV_PATH", "data/sample_videos.csv"),
            DATA_DIR / "sample_videos.csv",
        ),
        request_timeout=int(os.getenv("REQUEST_TIMEOUT", "15")),
        retry_total=int(os.getenv("REQUEST_RETRY_TOTAL", "3")),
        crawl_delay_min=float(os.getenv("CRAWL_DELAY_MIN", "1.0")),
        crawl_delay_max=float(os.getenv("CRAWL_DELAY_MAX", "2.0")),
        bilibili_cookie=os.getenv("BILIBILI_COOKIE", "").strip(),
        user_agents=DEFAULT_USER_AGENTS,
    )
