#!/usr/bin/env python3
"""
Convert HTML to Markdown

Usage:
    python convert_to_md.py --html "<html>..." --url "https://example.com"
    python convert_to_md.py --file page.html --url "https://example.com"
"""

import sys
import os
import json
import argparse

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from parser import HTMLParser
from converter import MarkdownConverter
from utils import clean_whitespace


def html_to_markdown(html: str, url: str = "", title: str = "") -> dict:
    """
    将 HTML 转换为 Markdown

    Args:
        html: HTML 字符串
        url: 页面 URL
        title: 页面标题

    Returns:
        dict: {
            "success": bool,
            "markdown": str,
            "title": str,
            "word_count": int
        }
    """
    try:
        parser = HTMLParser()
        soup = parser.parse(html)

        # 清理 HTML
        parser.clean_html(soup)

        # 处理相对 URL
        if url:
            parser.process_relative_urls(soup, url)

        # 提取标题
        if not title:
            title = parser.extract_title(soup)

        # 提取元数据
        metadata = parser.extract_metadata(soup, url)

        # 获取主要内容
        converter = MarkdownConverter()
        main_content = parser.extract_main_content(soup)

        if main_content:
            # 移除与标题重复的 h1
            for h1 in main_content.find_all("h1", recursive=True):
                h1.decompose()
            markdown = converter.convert(main_content, title, url, metadata)
        else:
            markdown = converter.convert(soup, title, url, metadata)

        markdown = clean_whitespace(markdown)
        word_count = len(markdown.split())

        return {
            "success": True,
            "markdown": markdown,
            "title": title,
            "word_count": word_count,
            "url": url
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(description="Convert HTML to Markdown")
    parser.add_argument("--html", help="HTML content string")
    parser.add_argument("--file", help="HTML file path")
    parser.add_argument("--url", default="", help="Source URL")
    parser.add_argument("--title", default="", help="Page title")
    parser.add_argument("--json", action="store_true", help="JSON output")

    args = parser.parse_args()

    # 获取 HTML
    if args.html:
        html = args.html
    elif args.file:
        if not os.path.exists(args.file):
            print(f"[ERROR] File not found: {args.file}", file=sys.stderr)
            sys.exit(1)
        with open(args.file, 'r', encoding='utf-8') as f:
            html = f.read()
    else:
        print("[ERROR] Must provide --html or --file", file=sys.stderr)
        sys.exit(1)

    # 转换
    result = html_to_markdown(html, args.url, args.title)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif result["success"]:
        print(result["markdown"])
    else:
        print(f"[ERROR] {result.get('error', 'Unknown error')}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()