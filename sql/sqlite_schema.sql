CREATE TABLE IF NOT EXISTS videos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rank INTEGER NOT NULL,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    uploader TEXT NOT NULL,
    publish_time TEXT NOT NULL,
    duration_seconds INTEGER NOT NULL DEFAULT 0,
    description TEXT NOT NULL,
    aid INTEGER NOT NULL,
    bvid TEXT NOT NULL,
    video_url TEXT NOT NULL,
    cover_url TEXT NOT NULL,
    view_count INTEGER NOT NULL DEFAULT 0,
    like_count INTEGER NOT NULL DEFAULT 0,
    coin_count INTEGER NOT NULL DEFAULT 0,
    favorite_count INTEGER NOT NULL DEFAULT 0,
    reply_count INTEGER NOT NULL DEFAULT 0,
    share_count INTEGER NOT NULL DEFAULT 0,
    danmaku_count INTEGER NOT NULL DEFAULT 0,
    crawl_time TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_videos_rank ON videos(rank);
CREATE INDEX IF NOT EXISTS idx_videos_title ON videos(title);
CREATE INDEX IF NOT EXISTS idx_videos_bvid ON videos(bvid);
