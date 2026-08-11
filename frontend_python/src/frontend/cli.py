"""CLI entrypoint for headless frontend validation."""

from __future__ import annotations

import argparse
import json
import sys

from frontend.crawler_client import CrawlerClient


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Frontend crawler CLI")
    parser.add_argument("--url", default="fixture://sample_pages/index.html")
    parser.add_argument("--backend", default=None, help="Backend base URL")
    parser.add_argument("--health-only", action="store_true")
    args = parser.parse_args(argv)

    client = CrawlerClient(base_url=args.backend)
    try:
        if args.health_only:
            data = client.health()
        else:
            data = client.crawl(args.url)
    except Exception as exc:  # noqa: BLE001
        print("ERROR: {0}".format(exc), file=sys.stderr)
        return 1

    print(json.dumps(data, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
