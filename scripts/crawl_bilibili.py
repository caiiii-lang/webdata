import argparse
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config import load_settings
from crawler import (
    crawl_bulk_dataset,
    crawl_combined,
    crawl_popular,
    crawl_ranking,
    export_records_to_csv,
)


def parse_args():
    parser = argparse.ArgumentParser(description="Crawl Bilibili ranking videos.")
    parser.add_argument(
        "--output",
        default="data/bilibili_ranking.csv",
        help="Output CSV path.",
    )
    parser.add_argument(
        "--source",
        choices=("ranking", "popular", "combined", "bulk"),
        default="popular",
        help="Data source mode.",
    )
    parser.add_argument(
        "--rid",
        type=int,
        default=0,
        help="Bilibili ranking rid, 0 means all partitions.",
    )
    parser.add_argument(
        "--type",
        default="all",
        help="Ranking type, default is all.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=200,
        help="Maximum number of records to export.",
    )
    parser.add_argument(
        "--pages",
        type=int,
        default=10,
        help="How many popular pages to crawl.",
    )
    parser.add_argument(
        "--page-size",
        type=int,
        default=20,
        help="How many records per popular page.",
    )
    parser.add_argument(
        "--pages-per-rid",
        type=int,
        default=5,
        help="How many pages to crawl for each main category when source=bulk.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    settings = load_settings()
    output_path = Path(args.output)
    if not output_path.is_absolute():
        output_path = ROOT_DIR / output_path

    if args.source == "ranking":
        records = crawl_ranking(
            settings,
            rid=args.rid,
            ranking_type=args.type,
            limit=args.limit,
        )
    elif args.source == "popular":
        records = crawl_popular(
            settings,
            page_count=args.pages,
            page_size=args.page_size,
            limit=args.limit,
        )
    elif args.source == "bulk":
        records = crawl_bulk_dataset(
            settings,
            limit=args.limit,
            pages_per_rid=args.pages_per_rid,
            page_size=args.page_size,
        )
    else:
        records = crawl_combined(
            settings,
            ranking_limit=min(args.limit, 100),
            popular_pages=args.pages,
            popular_page_size=args.page_size,
            limit=args.limit,
        )
    export_records_to_csv(records, output_path)
    print(f"Crawled {len(records)} records into {output_path}.")


if __name__ == "__main__":
    main()
