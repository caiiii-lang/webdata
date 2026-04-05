from urllib.parse import quote, urlsplit

import werkzeug
import werkzeug.urls


def _patch_werkzeug():
    if not hasattr(werkzeug.urls, "url_quote"):
        werkzeug.urls.url_quote = quote

    if not hasattr(werkzeug.urls, "url_parse"):
        werkzeug.urls.url_parse = urlsplit

    if not hasattr(werkzeug, "__version__"):
        werkzeug.__version__ = "3"


_patch_werkzeug()
