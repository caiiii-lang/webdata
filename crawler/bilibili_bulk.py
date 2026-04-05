import json
from datetime import datetime
from typing import Iterable, List

from .bilibili_fetch import export_records_to_csv
from .client import CrawlerClient
from .models import BiliVideoRecord


NEWLIST_API_URL = "https://api.bilibili.com/x/web-interface/newlist"
NEWLIST_REFERER = "https://www.bilibili.com/"
MAIN_RIDS = [1, 3, 4, 5, 11, 13, 23, 36, 119, 129, 155, 160, 181, 188, 202, 211, 217, 223]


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
        video_url=(
            f"https://www.bilibili.com/video/{bvid}"
            if bvid
            else str(item.get("short_link_v2") or "")
        ),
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


def _dedupe_and_rerank(records: List[BiliVideoRecord], limit: int) -> List[BiliVideoRecord]:
    unique = []
    seen = set()
    for record in records:
        if not record.bvid or record.bvid in seen:
            continue
        seen.add(record.bvid)
        unique.append(record)
        if len(unique) >= max(0, limit):
            break
    for index, record in enumerate(unique, start=1):
        record.rank = index
    return unique


def crawl_bulk_dataset(
    settings,
    limit: int = 4000,
    pages_per_rid: int = 5,
    page_size: int = 50,
    rids: Iterable[int] = (),
) -> List[BiliVideoRecord]:
    client = CrawlerClient(settings)
    crawl_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    records: List[BiliVideoRecord] = []
    rid_list = list(rids) if rids else MAIN_RIDS
    page_size = max(1, min(int(page_size), 50))
    pages_per_rid = max(1, int(pages_per_rid))

    for rid in rid_list:
        for page_number in range(1, pages_per_rid + 1):
            payload = client.get_text(
                NEWLIST_API_URL + f"?rid={int(rid)}&type=1&pn={page_number}&ps={page_size}",
                referer=NEWLIST_REFERER,
            )
            data = json.loads(payload)
            items = ((data.get("data") or {}).get("archives") or [])
            if not items:
                break
            start_rank = len(records) + 1
            for index, item in enumerate(items, start=start_rank):
                records.append(_normalize_record(item, rank=index, crawl_time=crawl_time))
            if len(records) >= max(0, limit * 2):
                break
            client.polite_sleep()
        if len(records) >= max(0, limit * 2):
            break

    return _dedupe_and_rerank(records, limit=limit)


__all__ = ["crawl_bulk_dataset", "export_records_to_csv", "MAIN_RIDS"]
