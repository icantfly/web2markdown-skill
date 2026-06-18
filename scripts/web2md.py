#!/usr/bin/env python3
"""
Web2Markdown - 将网页转换为 Markdown 格式

用法:
    python web2md.py <url> [options]

示例:
    python web2md.py https://example.com
    python web2md.py https://example.com -o ./output
"""

import sys
import os
import json

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from fetcher import WebFetcher
from parser import HTMLParser
from converter import MarkdownConverter
from utils import generate_filename, ensure_directory, clean_whitespace


def convert_url_to_markdown(url: str, timeout: int = 30, use_dynamic: bool = False,
                             use_stealth: bool = False, impersonate: str = "chrome") -> dict:
    """
    将 URL 转换为 Markdown

    Args:
        url: 网页 URL
        timeout: 请求超时时间
        use_dynamic: 是否使用动态模式（支持 JavaScript）
        use_stealth: 是否使用隐身模式（绕过反爬）
        impersonate: 模拟的浏览器类型

    Returns:
        dict: {
            "success": bool,
            "markdown": str,
            "title": str,
            "url": str,
            "error": str (如果失败)
        }
    """
    try:
        # 1. 获取网页
        if use_dynamic:
            fetcher = WebFetcher.create_dynamic_fetcher(timeout=timeout)
        elif use_stealth:
            fetcher = WebFetcher.create_stealth_fetcher(timeout=timeout, impersonate=impersonate)
        else:
            fetcher = WebFetcher(timeout=timeout, impersonate=impersonate)
        success, metadata, error = fetcher.fetch_with_metadata(url)

        if not success:
            return {
                "success": False,
                "error": error,
                "url": url
            }

        html = metadata["html"]
        final_url = metadata["final_url"]

        # 2. 解析 HTML
        parser = HTMLParser()
        soup = parser.parse(html)

        # 清理 HTML
        parser.clean_html(soup)

        # 处理相对 URL
        parser.process_relative_urls(soup, final_url)

        # 3. 提取信息
        title = parser.extract_title(soup)
        metadata_info = parser.extract_metadata(soup, final_url)

        # 4. 转换 Markdown
        converter = MarkdownConverter()
        main_content = parser.extract_main_content(soup)

        if main_content:
            # 移除与标题重复的 h1
            for h1 in main_content.find_all("h1", recursive=True):
                h1.decompose()
            markdown = converter.convert(main_content, title, final_url, metadata_info)
        else:
            markdown = converter.convert(soup, title, final_url, metadata_info)

        markdown = clean_whitespace(markdown)

        # 5. 统计
        word_count = len(markdown.split())

        return {
            "success": True,
            "markdown": markdown,
            "title": title,
            "url": final_url,
            "word_count": word_count,
            "char_count": len(markdown)
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "url": url
        }


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("Usage: python web2md.py <url> [options]")
        print("       python web2md.py --json <url>  # JSON output")
        sys.exit(1)

    # 检查 JSON 模式
    json_mode = "--json" in sys.argv
    if json_mode:
        sys.argv.remove("--json")

    url = sys.argv[1]
    output_file = None
    timeout = 30

    # 解析可选参数
    for i, arg in enumerate(sys.argv[2:], 2):
        if arg in ("-o", "--output") and i < len(sys.argv):
            output_file = sys.argv[i]
        elif arg in ("-t", "--timeout") and i < len(sys.argv):
            try:
                timeout = int(sys.argv[i])
            except ValueError:
                pass

    # 执行转换
    result = convert_url_to_markdown(url, timeout)

    if json_mode:
        # JSON 输出模式
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif result["success"]:
        # 普通模式 - 输出 Markdown
        if output_file:
            ensure_directory(os.path.dirname(output_file) or ".")
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(result["markdown"])
            print(f"[OK] Saved to: {output_file}")
            print(f"[OK] Title: {result['title']}")
            print(f"[OK] Word count: {result['word_count']}")
        else:
            print(result["markdown"])
    else:
        print(f"[ERROR] {result['error']}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()