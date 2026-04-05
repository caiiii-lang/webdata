import runtime_compat  # noqa: F401

from flask import Flask, abort, render_template, request

from config import load_settings

from .bootstrap import ensure_bootstrap_data
from .repository import fetch_all_videos, fetch_video_by_id
from .video_analytics import (
    build_overview,
    category_distribution,
    duration_distribution,
    filter_videos,
    keyword_distribution,
    list_categories,
    view_distribution,
)


def create_app(settings=None):
    settings = settings or load_settings()
    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.secret_key
    app.config["SETTINGS"] = settings

    ensure_bootstrap_data(settings)

    @app.context_processor
    def inject_globals():
        return {"app_title": settings.app_title}

    @app.route("/")
    def index():
        videos = fetch_all_videos(settings)
        chart_payload = {
            "category": category_distribution(videos, limit=8),
            "views": view_distribution(videos),
            "duration": duration_distribution(videos),
            "keywords": keyword_distribution(videos, limit=18),
        }
        return render_template(
            "bili_index.html",
            videos=videos[:6],
            overview=build_overview(videos),
            chart_payload=chart_payload,
        )

    @app.route("/list")
    def video_list():
        videos = fetch_all_videos(settings)
        keyword = request.args.get("q", "")
        category = request.args.get("category", "")
        page = max(int(request.args.get("page", "1")), 1)
        page_size = 12

        filtered = filter_videos(videos, keyword=keyword, category=category)
        total = len(filtered)
        total_pages = max((total + page_size - 1) // page_size, 1)
        page = min(page, total_pages)
        start = (page - 1) * page_size
        end = start + page_size

        return render_template(
            "bili_list.html",
            videos=filtered[start:end],
            categories=list_categories(videos),
            current_keyword=keyword,
            current_category=category,
            page=page,
            total_pages=total_pages,
            total=total,
        )

    @app.route("/detail/<int:video_id>")
    def detail(video_id: int):
        video = fetch_video_by_id(settings, video_id)
        if not video:
            abort(404)
        return render_template("bili_detail.html", video=video)

    @app.route("/charts")
    def charts():
        videos = fetch_all_videos(settings)
        chart_payload = {
            "category": category_distribution(videos, limit=12),
            "views": view_distribution(videos),
            "duration": duration_distribution(videos),
            "keywords": keyword_distribution(videos, limit=24),
        }
        return render_template(
            "bili_charts.html",
            overview=build_overview(videos),
            chart_payload=chart_payload,
        )

    return app
