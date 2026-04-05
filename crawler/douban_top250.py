import csv
import re
from datetime import datetime
from pathlib import Path
from typing import Iterable, List

from lxml import html

from .client import CrawlerClient
from .models import MovieRecord


BASE_URL = "https://movie.douban.com"
TOP250_URL = f"{BASE_URL}/top250"


def _normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "")).strip()


def _extract_director(first_line: str) -> str:
    match = re.search(r"导演:\s*(.*?)(?=\s+主演:|\s+\d{4}\s*/|$)", first_line)
    if match:
        return _normalize_text(match.group(1))
    return "未知导演"


def _extract_year(second_line: str):
    match = re.search(r"\b(19|20)\d{2}\b", second_line)
    if match:
        return int(match.group(0))
    return None


def _extract_region_and_category(second_line: str):
    parts = [part.strip() for part in second_line.split("/") if part.strip()]
    if not parts:
        return "未知地区", "未分类"

    first_part = parts[0]
    if re.fullmatch(r"(19|20)\d{2}", first_part):
        parts = parts[1:]

    region = parts[0] if parts else "未知地区"
    category = "/".join(parts[1:]) if len(parts) > 1 else "未分类"
    return region, category or "未分类"


def parse_top250_page(page_text: str, crawl_time: str) -> List[MovieRecord]:
    tree = html.fromstring(page_text)
    records: List[MovieRecord] = []

    for item in tree.xpath('//ol[contains(@class, "grid_view")]/li'):
        rank_text = _normalize_text("".join(item.xpath(".//em/text()")))
        title_nodes = [
            _normalize_text(node)
            for node in item.xpath('.//span[contains(@class, "title")]/text()')
            if _normalize_text(node)
        ]
        info_lines = [
            _normalize_text(node)
            for node in item.xpath('.//div[contains(@class, "bd")]//p[1]/text()')
            if _normalize_text(node)
        ]
        first_line = info_lines[0] if info_lines else ""
        second_line = info_lines[1] if len(info_lines) > 1 else ""

        score_text = _normalize_text(
            "".join(item.xpath('.//span[contains(@class, "rating_num")]/text()'))
        )
        votes_text = _normalize_text(
            "".join(item.xpath('.//div[contains(@class, "star")]/span[last()]/text()'))
        )
        source_url = _normalize_text(
            "".join(item.xpath('.//div[contains(@class, "hd")]//a/@href'))
        )
        summary = _normalize_text(
            "".join(item.xpath('.//span[contains(@class, "inq")]/text()'))
        )

        if not title_nodes or not score_text:
            continue

        votes_match = re.search(r"\d+", votes_text.replace(",", ""))
        votes = int(votes_match.group(0)) if votes_match else 0
        director = _extract_director(first_line)
        publish_year = _extract_year(second_line)
        region, category = _extract_region_and_category(second_line)

        records.append(
            MovieRecord(
                rank=int(rank_text or 0),
                title=title_nodes[0],
                category=category,
                score=float(score_text),
                author_or_director=director,
                publish_year=publish_year,
                summary=summary or "榜单页未提供摘要，可后续补抓详情页。",
                region=region,
                votes=votes,
                source_url=source_url,
                crawl_time=crawl_time,
            )
        )

    return records


def crawl_top250(settings, max_pages: int = 10) -> List[MovieRecord]:
    client = CrawlerClient(settings)
    records: List[MovieRecord] = []
    crawl_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for page_index in range(max(0, min(max_pages, 10))):
        start = page_index * 25
        url = f"{TOP250_URL}?start={start}"
        page_text = client.get_text(url, referer=TOP250_URL)
        records.extend(parse_top250_page(page_text, crawl_time))
        client.polite_sleep()

    return records


def export_records_to_csv(records: Iterable[MovieRecord], output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.DictWriter(
            fp,
            fieldnames=[
                "rank",
                "title",
                "category",
                "score",
                "author_or_director",
                "publish_year",
                "summary",
                "region",
                "votes",
                "source_url",
                "crawl_time",
            ],
        )
        writer.writeheader()
        for record in records:
            writer.writerow(record.to_dict())
