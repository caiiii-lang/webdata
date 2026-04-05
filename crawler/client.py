import random
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry


class CrawlerClient:
    def __init__(self, settings):
        self.settings = settings
        self.session = requests.Session()
        retries = Retry(
            total=settings.retry_total,
            read=settings.retry_total,
            connect=settings.retry_total,
            backoff_factor=1,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET",),
        )
        adapter = HTTPAdapter(max_retries=retries)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def build_headers(self, referer: str = ""):
        headers = {
            "User-Agent": random.choice(self.settings.user_agents),
            "Accept": (
                "text/html,application/xhtml+xml,application/xml;q=0.9,"
                "image/avif,image/webp,*/*;q=0.8"
            ),
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
            "DNT": "1",
        }
        if referer:
            headers["Referer"] = referer
        if self.settings.bilibili_cookie:
            headers["Cookie"] = self.settings.bilibili_cookie
        return headers

    def get_text(self, url: str, referer: str = "") -> str:
        response = self.session.get(
            url,
            headers=self.build_headers(referer=referer),
            timeout=self.settings.request_timeout,
        )
        response.raise_for_status()
        response.encoding = "utf-8"
        return response.text

    def polite_sleep(self):
        time.sleep(
            random.uniform(
                self.settings.crawl_delay_min,
                self.settings.crawl_delay_max,
            )
        )
