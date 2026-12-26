#!/usr/bin/env python3
"""Read posts from the official X API. Read-only. Standard library only.

Needs X_BEARER_TOKEN, or X_ACCESS_TOKEN for a user token, in the environment.
Every command prints its highest possible cost and stops unless --max-cost
covers it. Prices: docs.x.com/x-api/getting-started/pricing, checked 2026-12-27.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.x.com"
POST_READ, USER_READ = 0.005, 0.010
FIELDS = "created_at,public_metrics,author_id,referenced_tweets"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):  # never forward the token elsewhere
        return None


def get(path: str, params: dict | None = None) -> dict:
    token = os.environ.get("X_ACCESS_TOKEN") or os.environ.get("X_BEARER_TOKEN")
    if not token:
        raise SystemExit("error: set X_BEARER_TOKEN in the environment, or paste the numbers instead")
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "User-Agent": "x-skills"})
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        hint = {401: "the token was rejected", 402: "no API credits left", 403: "this app has no access",
                429: "rate limit reached; try again later"}.get(e.code, "request failed")
        raise SystemExit(f"error: X API returned {e.code}: {hint}")
    except urllib.error.URLError as e:
        raise SystemExit(f"error: cannot reach the X API: {e.reason}")


def collect(path: str, params: dict, limit: int, floor: int, page_key: str) -> list[dict]:
    posts, token = [], None
    while len(posts) < limit:
        size = min(100, limit - len(posts))
        if size < floor:  # asking for less than the API minimum would cost more than approved
            break
        page = get(path, {**params, "max_results": size, **({page_key: token} if token else {})})
        names = {u["id"]: u["username"] for u in page.get("includes", {}).get("users", [])}
        for t in page.get("data", []):
            kinds = {r["type"] for r in t.get("referenced_tweets", [])}
            posts.append({"id": t["id"], "text": t["text"], "posted_at": t["created_at"],
                          "author": names.get(t.get("author_id"), ""),
                          "kind": "reply" if "replied_to" in kinds else "post",
                          "metrics": t.get("public_metrics", {})})
        token = page.get("meta", {}).get("next_token")
        if not token:
            break
    return posts


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("user", help="recent posts from one account")
    p.add_argument("username")
    s = sub.add_parser("search", help="posts from the last 7 days")
    s.add_argument("query")
    for q in (p, s):
        q.add_argument("--limit", type=int, default=50, help="posts to read, 10-500")
        q.add_argument("--max-cost", type=float, help="most you agree to spend, in USD")
    a = ap.parse_args(argv)
    if not 10 <= a.limit <= 500:
        ap.error("--limit must be between 10 and 500")
    # Search expands authors, which can bill one user read per post.
    cost = a.limit * (POST_READ + USER_READ) if a.cmd == "search" else a.limit * POST_READ + USER_READ
    if a.max_cost is None or a.max_cost < cost:
        print(f"This can cost up to ${cost:.2f}. Ask the user, then repeat with --max-cost {cost:.2f}", file=sys.stderr)
        return 3
    if a.cmd == "user":
        name = a.username.lstrip("@")
        if not re.fullmatch(r"\w{1,15}", name, re.A):
            ap.error("not a valid username")
        uid = get(f"/2/users/by/username/{name}").get("data", {}).get("id")
        if not uid:
            raise SystemExit("error: account not found")
        posts = collect(f"/2/users/{uid}/tweets", {"tweet.fields": FIELDS, "exclude": "retweets"},
                        a.limit, 5, "pagination_token")
        for post in posts:
            post["author"] = name
    else:
        posts = collect("/2/tweets/search/recent",
                        {"query": a.query, "tweet.fields": FIELDS, "expansions": "author_id", "user.fields": "username"},
                        a.limit, 10, "next_token")
    seen = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    print(json.dumps({"posts": [{**x, "observed_at": seen} for x in posts]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
