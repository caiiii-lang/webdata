import csv
from pathlib import Path
from typing import Iterable, List, Optional

from .db import get_connection


VIDEO_COLUMNS = [
    "rank",
    "title",
    "category",
    "uploader",
    "publish_time",
    "duration_seconds",
    "description",
    "aid",
    "bvid",
    "video_url",
    "cover_url",
    "view_count",
    "like_count",
    "coin_count",
    "favorite_count",
    "reply_count",
    "share_count",
    "danmaku_count",
    "crawl_time",
]


def _row_to_dict(row):
    record = dict(row) if not isinstance(row, dict) else row
    publish_time = record.get("publish_time")
    if hasattr(publish_time, "strftime"):
        record["publish_time"] = publish_time.strftime("%Y-%m-%d %H:%M:%S")
    return record


def _csv_source_path(settings) -> Path:
    return settings.csv_data_path


def _normalize_csv_row(index: int, row: dict):
    return {
        "id": index,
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


def _load_csv_videos(settings) -> List[dict]:
    path = _csv_source_path(settings)
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as fp:
        reader = csv.DictReader(fp)
        rows = [_normalize_csv_row(index + 1, row) for index, row in enumerate(reader)]
    return sorted(rows, key=lambda item: (item["rank"], item["id"]))


def fetch_all_videos(settings) -> List[dict]:
    if settings.database_backend == "csv":
        return _load_csv_videos(settings)

    sql = (
        "SELECT id, rank, title, category, uploader, publish_time, duration_seconds, "
        "description, aid, bvid, video_url, cover_url, view_count, like_count, coin_count, "
        "favorite_count, reply_count, share_count, danmaku_count, crawl_time "
        "FROM videos ORDER BY rank ASC, id ASC"
    )
    with get_connection(settings) as conn:
        if settings.database_backend == "mysql":
            with conn.cursor() as cursor:
                cursor.execute(sql)
                return [_row_to_dict(row) for row in cursor.fetchall()]
        rows = conn.execute(sql).fetchall()
        return [_row_to_dict(row) for row in rows]


def fetch_video_by_id(settings, video_id: int) -> Optional[dict]:
    if settings.database_backend == "csv":
        for video in _load_csv_videos(settings):
            if video["id"] == video_id:
                return video
        return None

    sql = (
        "SELECT id, rank, title, category, uploader, publish_time, duration_seconds, "
        "description, aid, bvid, video_url, cover_url, view_count, like_count, coin_count, "
        "favorite_count, reply_count, share_count, danmaku_count, crawl_time "
        "FROM videos WHERE id = {}"
    )
    placeholder = "%s" if settings.database_backend == "mysql" else "?"
    with get_connection(settings) as conn:
        if settings.database_backend == "mysql":
            with conn.cursor() as cursor:
                cursor.execute(sql.format(placeholder), (video_id,))
                row = cursor.fetchone()
                return _row_to_dict(row) if row else None
        row = conn.execute(sql.format(placeholder), (video_id,)).fetchone()
        return _row_to_dict(row) if row else None


def count_videos(settings) -> int:
    if settings.database_backend == "csv":
        return len(_load_csv_videos(settings))

    with get_connection(settings) as conn:
        if settings.database_backend == "mysql":
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) AS total FROM videos")
                row = cursor.fetchone()
                return int(row["total"])
        row = conn.execute("SELECT COUNT(*) AS total FROM videos").fetchone()
        return int(row["total"])


def replace_videos(settings, rows: Iterable[dict]):
    items = list(rows)
    if settings.database_backend == "csv":
        path = _csv_source_path(settings)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8-sig", newline="") as fp:
            writer = csv.DictWriter(fp, fieldnames=VIDEO_COLUMNS)
            writer.writeheader()
            for item in items:
                writer.writerow({column: item.get(column) for column in VIDEO_COLUMNS})
        return

    columns_sql = ", ".join(VIDEO_COLUMNS)

    with get_connection(settings) as conn:
        if settings.database_backend == "mysql":
            placeholders = ", ".join(["%s"] * len(VIDEO_COLUMNS))
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM videos")
                cursor.executemany(
                    f"INSERT INTO videos ({columns_sql}) VALUES ({placeholders})",
                    [tuple(item.get(column) for column in VIDEO_COLUMNS) for item in items],
                )
            return

        placeholders = ", ".join(["?"] * len(VIDEO_COLUMNS))
        conn.execute("DELETE FROM videos")
        conn.executemany(
            f"INSERT INTO videos ({columns_sql}) VALUES ({placeholders})",
            [tuple(item.get(column) for column in VIDEO_COLUMNS) for item in items],
        )
