import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Iterable, List

from .client import CrawlerClient
from .models import BiliVideoRecord


RANKING_API_URL = "https://api.bilibili.com/x/web-interface/ranking/v2"
RANKING_REFERER = "https://www.bilibili.com/v/popular/rank/all"


def _normalize_cover_url(raw_url: str) -> str:
    if not raw_url:
        return ""
    if raw_url.startswith("//"):
        return f"https:{raw_url}"
    if raw_url.startswith("http://"):
        return raw_url.replace("http://", "https://", 1)
    return raw_url


def _normalize_publish_time(timestamp_value: int) -> str:
    return datetime.fromtimestamp(int(timestamp_value)).strftime("%Y-%m-%d %H:%M:%S")


def _normalize_duration(duration_value) -> int:
    try:
        return int(duration_value or 0)
    except (TypeError, ValueError):
        return 0


def _normalize_record(item: dict, rank: int, crawl_time: str) -> BiliVideoRecord:
    stat = item.get("stat") or {}
    owner = item.get("owner") or {}
    bvid = str(item.get("bvid") or "")
    return BiliVideoRecord(
        rank=rank,
        title=str(item.get("title") or "").strip(),
        category=str(item.get("tname") or "未分类").strip() or "未分类",
        uploader=str(owner.get("name") or "未知UP主").strip() or "未知UP主",
        publish_time=_normalize_publish_time(item.get("pubdate") or 0),
        duration_seconds=_normalize_duration(item.get("duration")),
        description=str(item.get("desc") or "").strip() or "该视频未提供简介。",
        aid=int(item.get("aid") or 0),
        bvid=bvid,
        video_url=f"https://www.bilibili.com/video/{bvid}" if bvid else str(item.get("short_link_v2") or ""),
        cover_url=_normalize_cover_url(str(item.get("pic") or "")),
        view_count=int(stat.get("view") or stat.get("vv") or 0),
        like_count=int(stat.get("like") or 0),
        coin_count=int(stat.get("coin") or 0),
        favorite_count=int(stat.get("favorite") or 0),
        reply_count=int(stat.get("reply") or 0),
        share_count=int(stat.get("share") or 0),
        danmaku_count=int(stat.get("danmaku") or 0),
        crawl_time=crawl_time,
    )


def crawl_ranking(
    settings,
    rid: int = 0,
    ranking_type: str = "all",
    limit: int = 100,
) -> List[BiliVideoRecord]:
    client = CrawlerClient(settings)
    crawl_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    payload = client.get_text(
        RANKING_API_URL + f"?rid={int(rid)}&type={ranking_type}",
        referer=RANKING_REFERER,
    )
    data = json.loads(payload)
    items = (data.get("data") or {}).get("list") or []
    records: List[BiliVideoRecord] = []
    for index, item in enumerate(items[: max(0, limit)], start=1):
        records.append(_normalize_record(item, rank=index, crawl_time=crawl_time))
    return records


def export_records_to_csv(records: Iterable[BiliVideoRecord], output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.DictWriter(
            fp,
            fieldnames=[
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
            ],
        )
        writer.writeheader()
        for record in records:
            writer.writerow(record.to_dict())
