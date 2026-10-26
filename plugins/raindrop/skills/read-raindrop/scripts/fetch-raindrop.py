#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, NoReturn
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


# Read-only Raindrop REST API client. Only GET requests to the endpoints listed
# in endpoints.json are allowed.

ALLOWLIST_PATH = Path(__file__).resolve().with_name("endpoints.json")
PER_PAGE = 50
# API requests normally complete quickly; this prevents a stalled network call
# from holding the skill open indefinitely.
REQUEST_TIMEOUT_SECONDS = 30
RATE_LIMIT_RETRIES = 2
MAX_RATE_LIMIT_WAIT_SECONDS = 60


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


def query_pair(value: str) -> tuple[str, str]:
    key, separator, parameter = value.partition("=")
    if not separator or not key:
        raise argparse.ArgumentTypeError("must be KEY=VALUE")
    return key, parameter


def field_list(value: str) -> list[str]:
    fields = [field.strip() for field in value.split(",") if field.strip()]
    if not fields:
        raise argparse.ArgumentTypeError("must list at least one field")
    return fields


def path_pattern(path: str) -> re.Pattern[str]:
    # Every path parameter is a numeric ID; system collections use negative IDs.
    parts = re.split(r"\{[^}]+\}", path)
    return re.compile("^" + r"-?\d+".join(re.escape(part) for part in parts) + "$")


def load_endpoints() -> tuple[str, list[tuple[re.Pattern[str], str, bool]]]:
    allowlist = json.loads(ALLOWLIST_PATH.read_text(encoding="utf-8"))
    allowed = [
        (path_pattern(endpoint["path"]), endpoint["path"], endpoint["paginated"])
        for endpoint in allowlist["endpoints"]
    ]
    return allowlist["api_base"], allowed


def parse_arguments(allowed: list[tuple[re.Pattern[str], str, bool]]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read from the Raindrop.io REST API with GET requests only.",
        epilog="Allowed paths: " + ", ".join(path for _, path, _ in allowed),
    )
    parser.add_argument("path", help="API path such as /raindrops/0 or /highlights")
    parser.add_argument(
        "--query",
        action="append",
        default=[],
        type=query_pair,
        metavar="KEY=VALUE",
        help="add a query parameter; repeat for more",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="follow every page of a paginated endpoint",
    )
    parser.add_argument(
        "--match",
        help="keep items with this text in any string value, ignoring case",
    )
    parser.add_argument(
        "--fields",
        type=field_list,
        help="comma-separated top-level fields to keep in each item",
    )
    parser.add_argument(
        "--limit",
        type=positive_integer,
        help="return at most this many items",
    )
    return parser.parse_args()


def resolve_path(path: str, allowed: list[tuple[re.Pattern[str], str, bool]]) -> bool:
    for pattern, _, paginated in allowed:
        if pattern.match(path):
            return paginated
    fail(f'"{path}" is not an allowed read-only path. Run with --help to list them.')


def request_json(url: str, token: str) -> dict[str, Any]:
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
        },
    )

    for attempt in range(RATE_LIMIT_RETRIES + 1):
        try:
            with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
                payload = json.load(response)
            break
        except HTTPError as error:
            if error.code == 429 and attempt < RATE_LIMIT_RETRIES:
                time.sleep(rate_limit_wait(error.headers.get("X-RateLimit-Reset")))
                continue
            raise RuntimeError(
                f"Raindrop API request failed with status {error.code}{error_detail(error)}."
            ) from None
        except URLError as error:
            raise RuntimeError(f"Raindrop API request failed: {error.reason}.") from None
        except OSError:
            # Before Python 3.10, a read timeout is socket.timeout rather than TimeoutError.
            raise RuntimeError("Raindrop API request failed or timed out.") from None
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise RuntimeError("Raindrop API returned invalid JSON.") from None

    if not isinstance(payload, dict) or payload.get("result") is False:
        raise RuntimeError(f"Raindrop API returned an unsuccessful response{error_detail(payload)}.")
    return payload


def rate_limit_wait(reset: str | None) -> float:
    try:
        wait = float(reset) - time.time() if reset else MAX_RATE_LIMIT_WAIT_SECONDS
    except ValueError:
        wait = MAX_RATE_LIMIT_WAIT_SECONDS
    return min(max(wait, 1), MAX_RATE_LIMIT_WAIT_SECONDS)


def error_detail(source: HTTPError | object) -> str:
    payload = source
    if isinstance(source, HTTPError):
        try:
            payload = json.load(source)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return ""
    if isinstance(payload, dict):
        message = payload.get("errorMessage") or payload.get("error")
        if isinstance(message, str) and message:
            return f": {message}"
    return ""


def fetch_all(url: str, query: dict[str, str], token: str, limit: int | None) -> dict[str, Any]:
    query = {**query, "perpage": str(PER_PAGE)}
    result: dict[str, Any] | None = None
    # Key by ID because items saved mid-fetch can shift later pages.
    items: dict[str, Any] = {}
    page = 0
    while True:
        payload = request_json(f"{url}?{urlencode({**query, 'page': page})}", token)
        page_items = payload.get("items")
        if not isinstance(page_items, list):
            raise RuntimeError("Raindrop API returned an unexpected response.")
        if result is None:
            result = payload
        for item in page_items:
            key = str(item.get("_id")) if isinstance(item, dict) and "_id" in item else f"#{len(items)}"
            items.setdefault(key, item)

        if len(page_items) < PER_PAGE or (limit is not None and len(items) >= limit):
            break
        page += 1

    result["items"] = list(items.values())
    return result


def contains(value: object, needle: str) -> bool:
    if isinstance(value, str):
        return needle in value.casefold()
    if isinstance(value, dict):
        return any(contains(item, needle) for item in value.values())
    if isinstance(value, list):
        return any(contains(item, needle) for item in value)
    return False


def project(item: object, fields: list[str]) -> object:
    if not isinstance(item, dict):
        return item
    return {field: item[field] for field in fields if field in item}


def shape(payload: dict[str, Any], options: argparse.Namespace) -> dict[str, Any]:
    items = payload.get("items")
    if isinstance(items, list):
        if options.match is not None:
            needle = options.match.casefold()
            items = [item for item in items if contains(item, needle)]
            # The API's total no longer describes the filtered items.
            payload.pop("count", None)
        if options.limit is not None:
            items = items[: options.limit]
        if options.fields:
            items = [project(item, options.fields) for item in items]
        payload["items"] = items
    elif options.match is not None or options.limit is not None:
        fail("--match and --limit apply only to responses with an items list.")

    if options.fields and isinstance(payload.get("item"), dict):
        payload["item"] = project(payload["item"], options.fields)
    return payload


def main() -> None:
    api_base, allowed = load_endpoints()
    options = parse_arguments(allowed)
    path = "/" + options.path.strip().lstrip("/")
    if "?" in path or "#" in path:
        fail("Pass query parameters with --query KEY=VALUE instead of in the path.")
    paginated = resolve_path(path, allowed)
    if options.all and not paginated:
        fail(f'"{path}" is not paginated, so --all does not apply.')

    token = os.environ.get("RAINDROP_TOKEN")
    if not token:
        fail("RAINDROP_TOKEN is not available in the environment.")

    url = api_base + path
    query = dict(options.query)
    try:
        if options.all:
            payload = fetch_all(url, query, token, None if options.match else options.limit)
        else:
            payload = request_json(f"{url}?{urlencode(query)}" if query else url, token)
    except RuntimeError as error:
        fail(str(error))

    # Write UTF-8 bytes so non-ASCII content survives consoles with other encodings.
    output = json.dumps(shape(payload, options), ensure_ascii=False, indent=2) + "\n"
    sys.stdout.buffer.write(output.encode("utf-8"))


if __name__ == "__main__":
    main()
