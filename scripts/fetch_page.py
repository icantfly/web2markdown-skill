#!/usr/bin/env python3
"""
Fetch webpage HTML content

Usage:
    python fetch_page.py <url>
"""

import sys
import os
import json

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from fetcher import WebFetcher


def fetch_page(url: str, timeout: int = 30) -> dict:
    """Fetch webpage and return HTML + metadata"""
    fetcher = WebFetcher(timeout=timeout)
    success, metadata, error = fetcher.fetch_with_metadata(url)

    if success:
        return {
            "success": True,
            "html": metadata["html"],
            "url": metadata["final_url"],
            "status_code": metadata["status_code"],
            "encoding": metadata.get("encoding", "unknown")
        }
    else:
        return {
            "success": False,
            "error": error,
            "url": url
        }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python fetch_page.py <url>")
        sys.exit(1)

    url = sys.argv[1]
    result = fetch_page(url)

    # JSON output for Claude integration
    print(json.dumps(result, ensure_ascii=False, indent=2))