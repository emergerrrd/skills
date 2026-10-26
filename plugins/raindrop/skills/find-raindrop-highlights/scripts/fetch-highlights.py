#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from typing import Any, NoReturn
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


# Raindrop REST API reference: https://developer.raindrop.io/v1/highlights

# Every color the Raindrop API accepts. Yellow is its default.
VALID_COLORS = (
    "blue",
    "brown",
    "cyan",
    "gray",
    "green",
    "indigo",
    "orange",
    "pink",
    "purple",
    "red",
    "teal",
    "yellow",
)
ENDPOINT = "https://api.raindrop.io/rest/v1/highlights"
PER_PAGE = 50
# API requests normally complete quickly; this prevents a stalled network call
# from holding the skill open indefinitely.
REQUEST_TIMEOUT_SECONDS = 30


def fail(message: str) -> NoReturn:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def positive_integer(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return parsed


def iso_timestamp(value: str) -> float:
    parsed = parse_timestamp(value)
    if parsed is None:
        raise argparse.ArgumentTypeError(f'invalid ISO date or time "{value}"')
    return parsed


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch and filter Raindrop.io highlights.",
        epilog=f"Colors: {', '.join(VALID_COLORS)}",
    )
    parser.add_argument(
        "--color",
        action="append",
        choices=VALID_COLORS,
        type=str.lower,
        help="match a color; repeat to match any specified color",
    )
    parser.add_argument(
        "--search",
        help="match text in the highlight, title, note, tags, or link",
    )
    parser.add_argument(
        "--tag",
        action="append",
        default=[],
        help="match a tag, ignoring case; repeat to match any specified tag",
    )
    parser.add_argument(
        "--since",
        type=iso_timestamp,
        help="include highlights created on or after an ISO date or time",
    )
    parser.add_argument(
        "--limit",
        type=positive_integer,
        help="return at most this many highlights after sorting",
    )
    return parser.parse_args()


def parse_timestamp(value: object) -> float | None:
    if not isinstance(value, str) or not value:
        return None
    normalized = f"{value[:-1]}+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.timestamp()


def text(value: object) -> str:
    return "" if value is None else str(value)


def matches(
    item: dict[str, Any],
    colors: set[str] | None,
    tags: set[str],
    search: str | None,
    since: float | None,
) -> bool:
    # Raindrop treats a missing color as yellow.
    color = text(item.get("color") or "yellow").casefold()
    if colors is not None and color not in colors:
        return False

    raw_tags = item.get("tags")
    item_tags = [text(tag).casefold() for tag in raw_tags] if isinstance(raw_tags, list) else []
    if tags and not any(tag in tags for tag in item_tags):
        return False

    if search is not None:
        searchable = "\n".join(
            [
                text(item.get("text")),
                text(item.get("title")),
                text(item.get("note")),
                text(item.get("link")),
                *item_tags,
            ]
        ).casefold()
        if search not in searchable:
            return False

    if since is not None:
        created = parse_timestamp(item.get("created"))
        if created is None or created < since:
            return False

    return True


def fetch_page(token: str, page: int) -> list[dict[str, Any]]:
    query = urlencode({"page": page, "perpage": PER_PAGE})
    request = Request(
        f"{ENDPOINT}?{query}",
        headers={
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
        },
    )

    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            payload = json.load(response)
    except HTTPError as error:
        raise RuntimeError(
            f"Raindrop API request failed with status {error.code}."
        ) from None
    except URLError as error:
        raise RuntimeError(f"Raindrop API request failed: {error.reason}.") from None
    except OSError:
        # Before Python 3.10, a read timeout is socket.timeout rather than TimeoutError.
        raise RuntimeError("Raindrop API request failed or timed out.") from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise RuntimeError("Raindrop API returned invalid JSON.") from None

    if not isinstance(payload, dict) or payload.get("result") is not True:
        raise RuntimeError("Raindrop API returned an unexpected response.")
    items = payload.get("items")
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise RuntimeError("Raindrop API returned an unexpected response.")
    return items


def fetch_highlights(options: argparse.Namespace, token: str) -> list[dict[str, Any]]:
    colors = set(options.color) if options.color else None
    tags = {tag.casefold() for tag in options.tag}
    search = options.search.casefold() if options.search is not None else None

    # Key by ID because highlights saved mid-fetch can shift later pages.
    highlights: dict[str, dict[str, Any]] = {}
    page = 0
    while True:
        items = fetch_page(token, page)
        for item in items:
            if not matches(item, colors, tags, search, options.since):
                continue
            item_id = text(item.get("_id"))
            if not item_id:
                raise RuntimeError("Raindrop API returned a highlight without an ID.")
            raw_tags = item.get("tags")
            highlights[item_id] = {
                "id": item_id,
                "text": text(item.get("text")),
                "title": text(item.get("title")),
                "note": text(item.get("note")),
                "created": item.get("created") if isinstance(item.get("created"), str) else None,
                "tags": [text(tag) for tag in raw_tags] if isinstance(raw_tags, list) else [],
                "link": text(item.get("link")),
            }

        if len(items) < PER_PAGE:
            break
        page += 1

    result = sorted(
        highlights.values(),
        key=lambda item: parse_timestamp(item["created"]) or 0,
        reverse=True,
    )
    return result if options.limit is None else result[: options.limit]


def main() -> None:
    options = parse_arguments()
    token = os.environ.get("RAINDROP_TOKEN")
    if not token:
        fail("RAINDROP_TOKEN is not available in the environment.")

    try:
        result = fetch_highlights(options, token)
    except RuntimeError as error:
        fail(str(error))

    # Write UTF-8 bytes so non-ASCII highlights survive consoles with other encodings.
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    sys.stdout.buffer.write(output.encode("utf-8"))


if __name__ == "__main__":
    main()
