import argparse
import csv
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config import load_settings
from webapp.repository import replace_videos


def parse_args():
    parser = argparse.ArgumentParser(description="Import movie CSV into database.")
    parser.add_argument(
        "--input",
        default="data/sample_videos.csv",
        help="CSV file path.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    settings = load_settings()
    input_path = Path(args.input)
    if not input_path.is_absolute():
        input_path = ROOT_DIR / input_path

    with input_path.open("r", encoding="utf-8-sig", newline="") as fp:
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
    print(f"Imported {len(rows)} rows from {input_path}.")


if __name__ == "__main__":
    main()
