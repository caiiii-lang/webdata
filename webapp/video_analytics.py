import math
import re
from collections import Counter


ZH_STOPWORDS = {
    "视频",
    "投稿",
    "转载",
    "喜欢",
    "一起",
    "真的",
    "已经",
    "就是",
    "大家",
    "一个",
    "我们",
    "你们",
}

EN_STOPWORDS = {
    "video",
    "bilibili",
    "with",
    "that",
    "this",
    "from",
    "into",
    "the",
}


def split_categories(value: str):
    return [item.strip() for item in re.split(r"[/、,， ]+", value or "") if item.strip()]


def format_duration(seconds: int) -> str:
    total_seconds = int(seconds or 0)
    minutes, second = divmod(total_seconds, 60)
    hours, minute = divmod(minutes, 60)
    if hours:
        return f"{hours:02d}:{minute:02d}:{second:02d}"
    return f"{minute:02d}:{second:02d}"


def human_count(value: int) -> str:
    raw = int(value or 0)
    if raw >= 100000000:
        return f"{raw / 100000000:.2f}亿"
    if raw >= 10000:
        return f"{raw / 10000:.2f}万"
    return str(raw)


def build_overview(videos):
    total = len(videos)
    if not total:
        return {
            "total": 0,
            "top_category": "暂无数据",
            "total_views": 0,
            "total_likes": 0,
            "avg_duration": "00:00",
            "latest_publish_time": "暂无数据",
            "text_volume": 0,
        }

    categories = category_distribution(videos)
    latest_publish_time = max((video.get("publish_time") or "" for video in videos), default="")
    return {
        "total": total,
        "top_category": categories[0]["label"] if categories else "暂无分类",
        "total_views": sum(int(video.get("view_count") or 0) for video in videos),
        "total_likes": sum(int(video.get("like_count") or 0) for video in videos),
        "avg_duration": format_duration(
            sum(int(video.get("duration_seconds") or 0) for video in videos) // total
        ),
        "latest_publish_time": latest_publish_time or "暂无数据",
        "text_volume": sum(len(video.get("description") or "") for video in videos),
    }


def category_distribution(videos, limit=10):
    counter = Counter()
    for video in videos:
        for category in split_categories(video.get("category", "")):
            counter[category] += 1
    return [{"label": label, "value": value} for label, value in counter.most_common(limit)]


def view_distribution(videos):
    buckets = {
        "0-10万": 0,
        "10-50万": 0,
        "50-100万": 0,
        "100万+": 0,
    }
    for video in videos:
        views = int(video.get("view_count") or 0)
        if views >= 1000000:
            buckets["100万+"] += 1
        elif views >= 500000:
            buckets["50-100万"] += 1
        elif views >= 100000:
            buckets["10-50万"] += 1
        else:
            buckets["0-10万"] += 1
    return [{"label": label, "value": value} for label, value in buckets.items()]


def duration_distribution(videos):
    buckets = {
        "0-3分钟": 0,
        "3-10分钟": 0,
        "10-20分钟": 0,
        "20分钟+": 0,
    }
    for video in videos:
        duration = int(video.get("duration_seconds") or 0)
        if duration >= 1200:
            buckets["20分钟+"] += 1
        elif duration >= 600:
            buckets["10-20分钟"] += 1
        elif duration >= 180:
            buckets["3-10分钟"] += 1
        else:
            buckets["0-3分钟"] += 1
    return [{"label": label, "value": value} for label, value in buckets.items()]


def keyword_distribution(videos, limit=24):
    counter = Counter()
    pattern = re.compile(r"[A-Za-z]{3,}|[\u4e00-\u9fff]{2,8}")

    for video in videos:
        combined = " ".join(
            [
                str(video.get("title") or ""),
                str(video.get("category") or ""),
                str(video.get("description") or ""),
                str(video.get("uploader") or ""),
            ]
        )
        for token in pattern.findall(combined):
            normalized = token.strip().lower()
            if not normalized:
                continue
            if re.fullmatch(r"[a-z]{1,2}", normalized):
                continue
            if normalized in ZH_STOPWORDS or normalized in EN_STOPWORDS:
                continue
            counter[normalized] += 1

    items = counter.most_common(limit)
    if not items:
        return []

    max_value = items[0][1]
    min_font = 14
    max_font = 34
    results = []
    for label, value in items:
        ratio = value / max_value if max_value else 0
        results.append(
            {
                "label": label,
                "value": value,
                "weight": int(math.ceil(min_font + ratio * (max_font - min_font))),
            }
        )
    return results


def list_categories(videos):
    return sorted(
        {category for video in videos for category in split_categories(video["category"])}
    )


def filter_videos(videos, keyword: str = "", category: str = ""):
    keyword = (keyword or "").strip().lower()
    category = (category or "").strip()

    filtered = []
    for video in videos:
        search_text = " ".join(
            [
                str(video.get("title") or ""),
                str(video.get("description") or ""),
                str(video.get("uploader") or ""),
                str(video.get("publish_time") or ""),
                str(video.get("category") or ""),
                str(video.get("bvid") or ""),
            ]
        ).lower()
        if keyword and keyword not in search_text:
            continue
        if category and category not in split_categories(video.get("category", "")):
            continue
        filtered.append(video)
    return filtered
