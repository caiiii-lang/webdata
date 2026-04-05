import math
import re
from collections import Counter


ZH_STOPWORDS = {
    "电影",
    "故事",
    "影片",
    "导演",
    "角色",
    "人生",
    "命运",
    "世界",
    "一个",
    "一种",
    "以及",
    "还有",
    "他们",
    "她们",
}

EN_STOPWORDS = {
    "film",
    "movie",
    "story",
    "about",
    "with",
    "into",
    "from",
    "that",
    "this",
}


def split_categories(value: str):
    return [item.strip() for item in re.split(r"[/、,， ]+", value or "") if item.strip()]


def build_overview(movies):
    total = len(movies)
    if not total:
        return {
            "total": 0,
            "avg_score": 0,
            "year_range": "暂无数据",
            "top_category": "暂无数据",
            "text_volume": 0,
            "total_votes": 0,
        }

    year_values = [movie["publish_year"] for movie in movies if movie.get("publish_year")]
    categories = category_distribution(movies)
    return {
        "total": total,
        "avg_score": round(sum(float(movie["score"]) for movie in movies) / total, 2),
        "year_range": (
            f"{min(year_values)} - {max(year_values)}"
            if year_values
            else "暂无年份"
        ),
        "top_category": categories[0]["label"] if categories else "暂无分类",
        "text_volume": sum(len(movie.get("summary") or "") for movie in movies),
        "total_votes": sum(int(movie.get("votes") or 0) for movie in movies),
    }


def category_distribution(movies, limit=10):
    counter = Counter()
    for movie in movies:
        for category in split_categories(movie.get("category", "")):
            counter[category] += 1
    return [{"label": label, "value": value} for label, value in counter.most_common(limit)]


def score_distribution(movies):
    buckets = {
        "9.5+": 0,
        "9.0-9.4": 0,
        "8.5-8.9": 0,
        "<8.5": 0,
    }
    for movie in movies:
        score = float(movie.get("score") or 0)
        if score >= 9.5:
            buckets["9.5+"] += 1
        elif score >= 9.0:
            buckets["9.0-9.4"] += 1
        elif score >= 8.5:
            buckets["8.5-8.9"] += 1
        else:
            buckets["<8.5"] += 1
    return [{"label": label, "value": value} for label, value in buckets.items()]


def year_distribution(movies, limit=12):
    counter = Counter()
    for movie in movies:
        year = movie.get("publish_year")
        if year:
            counter[int(year)] += 1
    items = sorted(counter.items(), key=lambda pair: pair[0])
    if len(items) > limit:
        items = items[-limit:]
    return [{"label": str(label), "value": value} for label, value in items]


def keyword_distribution(movies, limit=24):
    counter = Counter()
    pattern = re.compile(r"[A-Za-z]{3,}|[\u4e00-\u9fff]{2,8}")

    for movie in movies:
        combined = " ".join(
            [
                str(movie.get("title") or ""),
                str(movie.get("category") or ""),
                str(movie.get("summary") or ""),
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


def list_categories(movies):
    return sorted(
        {category for movie in movies for category in split_categories(movie["category"])}
    )


def filter_movies(movies, keyword: str = "", category: str = ""):
    keyword = (keyword or "").strip().lower()
    category = (category or "").strip()

    filtered = []
    for movie in movies:
        search_text = " ".join(
            [
                str(movie.get("title") or ""),
                str(movie.get("summary") or ""),
                str(movie.get("author_or_director") or ""),
                str(movie.get("publish_year") or ""),
                str(movie.get("category") or ""),
            ]
        ).lower()
        if keyword and keyword not in search_text:
            continue
        if category and category not in split_categories(movie.get("category", "")):
            continue
        filtered.append(movie)
    return filtered
