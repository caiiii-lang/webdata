from dataclasses import asdict, dataclass
from typing import Dict


@dataclass
class BiliVideoRecord:
    rank: int
    title: str
    category: str
    uploader: str
    publish_time: str
    duration_seconds: int
    description: str
    aid: int
    bvid: str
    video_url: str
    cover_url: str
    view_count: int
    like_count: int
    coin_count: int
    favorite_count: int
    reply_count: int
    share_count: int
    danmaku_count: int
    crawl_time: str

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)
