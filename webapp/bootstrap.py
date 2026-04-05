import csv
import shutil

from config import SQL_DIR

from .db import execute_sql_file
from .repository import count_videos, replace_videos


def ensure_bootstrap_data(settings):
    if settings.database_backend == "mysql":
        return

    if settings.database_backend == "sqlite":
        execute_sql_file(settings, SQL_DIR / "sqlite_schema.sql")
        if count_videos(settings) > 0:
            return
    else:
        settings.csv_data_path.parent.mkdir(parents=True, exist_ok=True)
        if not settings.csv_data_path.exists() and settings.sample_csv_path.exists():
            shutil.copyfile(settings.sample_csv_path, settings.csv_data_path)
        if count_videos(settings) > 0:
            return

    if not settings.sample_csv_path.exists():
        return

    with settings.sample_csv_path.open("r", encoding="utf-8-sig", newline="") as fp:
        reader = csv.DictReader(fp)
        rows = []
        for row in reader:
            rows.append(
                {
                    "rank": int(row["rank"]),
                    "title": row["title"],
                    "category": row["category"],
                    "uploader": row["uploader"],
                    "publish_time": row["publish_time"],
                    "duration_seconds": int(row["duration_seconds"]),
                    "description": row["description"],
                    "aid": int(row["aid"]),
                    "bvid": row["bvid"],
                    "video_url": row["video_url"],
                    "cover_url": row["cover_url"],
                    "view_count": int(row["view_count"]),
                    "like_count": int(row["like_count"]),
                    "coin_count": int(row["coin_count"]),
                    "favorite_count": int(row["favorite_count"]),
                    "reply_count": int(row["reply_count"]),
                    "share_count": int(row["share_count"]),
                    "danmaku_count": int(row["danmaku_count"]),
                    "crawl_time": row["crawl_time"],
                }
            )
        replace_videos(settings, rows)
