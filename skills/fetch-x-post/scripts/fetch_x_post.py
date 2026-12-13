#!/usr/bin/env python3
"""Fetch X (Twitter) post content without JS rendering or login via FxTwitter API (with oEmbed fallback)."""

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = (
    "Mozilla/5.0 (compatible; Google-Agent; "
    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
)

STATUS_RE = re.compile(
    r"https?://(?:www\.|mobile\.)?"
    r"(?:x\.com|twitter\.com|fxtwitter\.com|fixupx\.com|vxtwitter\.com|fixvx\.com)"
    r"/([^/?#]+)/status/(\d+)",
    re.IGNORECASE,
)


def parse_x_url(url: str):
    match = STATUS_RE.search(url.strip())
    if not match:
        raise ValueError(f"Unsupported or invalid X/Twitter status URL: {url}")
    return match.group(1), match.group(2)


def fetch_json(url: str, timeout: int = 15) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def format_fxtwitter(data: dict) -> dict:
    tweet = data.get("tweet") or data.get("status") or {}
    author = tweet.get("author") or {}
    media = tweet.get("media") or {}
    quote = tweet.get("quote")

    result = {
        "source": "fxtwitter",
        "id": tweet.get("id"),
        "url": tweet.get("url"),
        "created_at": tweet.get("created_at"),
        "author_name": author.get("name"),
        "author_handle": author.get("screen_name"),
        "text": tweet.get("text"),
        "lang": tweet.get("lang"),
        "replies": tweet.get("replies"),
        "retweets": tweet.get("retweets"),
        "likes": tweet.get("likes"),
        "views": tweet.get("views"),
        "media": {
            "photos": [p.get("url") for p in media.get("photos", []) if p.get("url")],
            "videos": [v.get("url") for v in media.get("videos", []) if v.get("url")],
        },
    }
    if quote:
        q_author = quote.get("author") or {}
        result["quoted_post"] = {
            "url": quote.get("url"),
            "author_name": q_author.get("name"),
            "author_handle": q_author.get("screen_name"),
            "text": quote.get("text"),
        }
    return result


def fetch_post(url: str) -> dict:
    user, status_id = parse_x_url(url)
    fx_url = f"https://api.fxtwitter.com/{user}/status/{status_id}"
    try:
        data = fetch_json(fx_url)
        if data.get("code") == 200 and (data.get("tweet") or data.get("status")):
            return format_fxtwitter(data)
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError):
        pass

    canonical_url = f"https://x.com/{user}/status/{status_id}"
    oembed_url = (
        "https://publish.x.com/oembed?url="
        + urllib.parse.quote(canonical_url, safe="")
    )
    oembed_data = fetch_json(oembed_url)
    return {
        "source": "oembed_fallback",
        "url": oembed_data.get("url", canonical_url),
        "author_name": oembed_data.get("author_name"),
        "author_url": oembed_data.get("author_url"),
        "html": oembed_data.get("html"),
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 fetch_x_post.py <x_status_url>", file=sys.stderr)
        sys.exit(1)

    try:
        result = fetch_post(sys.argv[1])
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
