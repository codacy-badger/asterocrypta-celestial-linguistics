"""Firecrawl /parse CLI — upload and parse HTML or PDF files.

Upload a local .html, .htm, .pdf, .docx, .doc, .odt, .rtf, .xlsx, or .xls
file to the Firecrawl v2 /parse endpoint and print the extracted markdown.

Usage:
    python examples/firecrawl_parse.py path/to/file.html
    python examples/firecrawl_parse.py path/to/report.pdf --format markdown summary
    python examples/firecrawl_parse.py path/to/page.html --only-main-content

Required environment:
    FIRECRAWL_API_KEY=fc-<your key>

Optional environment:
    FIRECRAWL_BASE_URL=https://api.firecrawl.dev/v2  (override for self-hosted)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import requests

FIRECRAWL_BASE_URL = os.environ.get(
    "FIRECRAWL_BASE_URL", "https://api.firecrawl.dev/v2"
).rstrip("/")

SUPPORTED_EXTENSIONS = {
    ".html", ".htm", ".pdf", ".docx", ".doc",
    ".odt", ".rtf", ".xlsx", ".xls",
}


def parse_file(
    path: Path,
    *,
    formats: list[str],
    only_main_content: bool,
    timeout_ms: int,
    api_key: str,
) -> dict:
    """Call POST /parse and return the response JSON."""
    url = f"{FIRECRAWL_BASE_URL}/parse"
    headers = {"Authorization": f"Bearer {api_key}"}

    options: dict = {
        "formats": formats,
        "onlyMainContent": only_main_content,
        "timeout": timeout_ms,
    }

    with path.open("rb") as fh:
        files = {"file": (path.name, fh, "application/octet-stream")}
        data = {"options": json.dumps(options)}
        response = requests.post(url, headers=headers, files=files, data=data, timeout=timeout_ms / 1000.0 + 10)

    response.raise_for_status()
    return response.json()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="firecrawl-parse",
        description="Upload and parse a local file with the Firecrawl v2 /parse endpoint.",
    )
    parser.add_argument(
        "file",
        type=Path,
        help="Path to the file to parse (.html, .htm, .pdf, .docx, etc.).",
    )
    parser.add_argument(
        "--format",
        dest="formats",
        nargs="+",
        default=["markdown"],
        metavar="FORMAT",
        choices=["markdown", "summary", "html", "rawHtml", "links", "images", "json"],
        help="One or more output formats (default: markdown).",
    )
    parser.add_argument(
        "--only-main-content",
        dest="only_main_content",
        action="store_true",
        help="Strip headers, navs, and footers (on by default; this flag is a no-op kept for clarity).",
    )
    parser.add_argument(
        "--include-boilerplate",
        dest="only_main_content",
        action="store_false",
        help="Include headers/navs/footers in the output.",
    )
    parser.set_defaults(only_main_content=True)
    parser.add_argument(
        "--timeout",
        type=int,
        default=30000,
        metavar="MS",
        help="Request timeout in milliseconds (default: 30000).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        metavar="FILE",
        help="Write output to FILE instead of stdout.",
    )
    parser.add_argument(
        "--raw-json",
        action="store_true",
        help="Print the full API response JSON instead of just the extracted text.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    api_key = os.environ.get("FIRECRAWL_API_KEY", "").strip()
    if not api_key:
        print(
            "Error: FIRECRAWL_API_KEY environment variable is not set.\n"
            "       Get a key at https://www.firecrawl.dev and set:\n"
            "           export FIRECRAWL_API_KEY=fc-...",
            file=sys.stderr,
        )
        return 1

    path: Path = args.file.expanduser().resolve()
    if not path.exists():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 1

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        print(
            f"Warning: extension '{path.suffix}' may not be supported. "
            f"Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}",
            file=sys.stderr,
        )

    try:
        result = parse_file(
            path,
            formats=args.formats,
            only_main_content=args.only_main_content,
            timeout_ms=args.timeout,
            api_key=api_key,
        )
    except requests.HTTPError as exc:
        body = exc.response.text if exc.response is not None else "(no response body)"
        print(f"Error: Firecrawl API returned {exc.response.status_code}: {body}", file=sys.stderr)
        return 1
    except requests.RequestException as exc:
        print(f"Error: request failed: {exc}", file=sys.stderr)
        return 1

    if args.raw_json:
        output_text = json.dumps(result, indent=2, ensure_ascii=False)
    else:
        data = result.get("data", {})
        parts: list[str] = []
        for fmt in args.formats:
            value = data.get(fmt)
            if value:
                parts.append(str(value))
        output_text = "\n\n---\n\n".join(parts) if parts else json.dumps(result, indent=2)

    if args.output:
        args.output.write_text(output_text, encoding="utf-8")
        print(f"Output written to {args.output}")
    else:
        print(output_text)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
