#!/usr/bin/env python3
"""Generate images through the public image2 API."""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


DEFAULT_BASE_URL = "https://image2.vip"
DEFAULT_MODEL = "gpt-image-2"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate images through the image2 API."
    )
    parser.add_argument("--prompt", required=True, help="Image prompt.")
    parser.add_argument(
        "--api-key",
        default=os.environ.get("IMAGE2_API_KEY"),
        help="image2 API key. Defaults to IMAGE2_API_KEY.",
    )
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--n", type=int, default=1)
    parser.add_argument("--size", default="auto")
    parser.add_argument("--quality", default="auto")
    parser.add_argument(
        "--response-format",
        choices=("url", "b64_json"),
        default="url",
        help="Return image URLs or base64 image data.",
    )
    parser.add_argument("--output-dir", default="./image2-output")
    parser.add_argument(
        "--no-download",
        action="store_true",
        help="Do not download URL results; only save response.json.",
    )
    return parser.parse_args()


def fail(message: str, code: int = 1) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(code)


def validate_args(args: argparse.Namespace) -> None:
    if not args.api_key:
        fail(
            "missing API key. Set IMAGE2_API_KEY or pass --api-key. "
            "Create a key at https://image2.vip/zh/settings/apikeys"
        )
    if len(args.prompt.strip()) < 2:
        fail("--prompt must contain at least 2 characters")
    if args.n < 1 or args.n > 4:
        fail("--n must be an integer between 1 and 4")


def request_json(url: str, api_key: str, payload: dict[str, Any]) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            data = response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        data = error.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(data)
        except json.JSONDecodeError:
            fail(f"HTTP {error.code}: {data}")
        explain_api_error(error.code, parsed)
    except urllib.error.URLError as error:
        fail(f"network error: {error.reason}")

    try:
        return json.loads(data)
    except json.JSONDecodeError:
        fail(f"API returned non-JSON response: {data}")


def explain_api_error(status: int, parsed: dict[str, Any]) -> None:
    error = parsed.get("error", {})
    message = error.get("message") or json.dumps(parsed, ensure_ascii=False)
    code = error.get("code")
    error_type = error.get("type")

    if status == 401:
        fail(f"authentication failed: {message}")
    if status == 429 or code == "insufficient_credits":
        fail(f"insufficient credits: {message}")
    if status == 400:
        fail(f"invalid request: {message}")
    fail(f"API error {status} ({error_type or 'unknown'} / {code or 'no_code'}): {message}")


def extension_from_content_type(content_type: str | None) -> str:
    if not content_type:
        return ".png"
    content_type = content_type.split(";")[0].strip().lower()
    return {
        "image/jpeg": ".jpg",
        "image/jpg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "image/gif": ".gif",
    }.get(content_type, ".png")


def extension_from_url(url: str) -> str | None:
    path = urllib.parse.urlparse(url).path
    suffix = Path(path).suffix.lower()
    if suffix in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
        return suffix
    return None


def download_image(url: str, output_dir: Path, index: int) -> Path:
    request = urllib.request.Request(url, headers={"User-Agent": "image2-skill/1.0"})
    with urllib.request.urlopen(request, timeout=180) as response:
        content = response.read()
        extension = extension_from_url(url) or extension_from_content_type(
            response.headers.get("Content-Type")
        )

    path = output_dir / f"image-{index}{extension}"
    path.write_bytes(content)
    return path


def save_base64_image(value: str, output_dir: Path, index: int) -> Path:
    extension = ".png"
    encoded = value
    if value.startswith("data:"):
        header, encoded = value.split(",", 1)
        content_type = header.split(";", 1)[0].removeprefix("data:")
        extension = extension_from_content_type(content_type)

    path = output_dir / f"image-{index}{extension}"
    path.write_bytes(base64.b64decode(encoded))
    return path


def main() -> None:
    args = parse_args()
    validate_args(args)

    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    endpoint = f"{args.base_url.rstrip('/')}/api/v1/images/generations"
    payload = {
        "model": args.model,
        "prompt": args.prompt.strip(),
        "n": args.n,
        "size": args.size,
        "quality": args.quality,
        "response_format": args.response_format,
    }

    response = request_json(endpoint, args.api_key, payload)
    response_path = output_dir / "response.json"
    response_path.write_text(
        json.dumps(response, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    saved_files: list[str] = []
    urls: list[str] = []

    for index, item in enumerate(response.get("data", []), start=1):
        if not isinstance(item, dict):
            continue
        if item.get("url"):
            url = str(item["url"])
            urls.append(url)
            if not args.no_download:
                saved_files.append(str(download_image(url, output_dir, index)))
        if item.get("b64_json"):
            saved_files.append(
                str(save_base64_image(str(item["b64_json"]), output_dir, index))
            )

    summary = {
        "ok": True,
        "created": response.get("created", int(time.time())),
        "response_path": str(response_path),
        "urls": urls,
        "saved_files": saved_files,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
