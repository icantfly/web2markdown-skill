"""
Web2Markdown - 命令行入口

将网页 URL 转换为 Markdown 格式
"""

import argparse
import sys
import os
from typing import List, Optional

from .fetcher import WebFetcher
from .parser import HTMLParser
from .converter import MarkdownConverter
from .utils import generate_filename, ensure_directory, clean_whitespace, get_timestamp


def convert_url(url: str, args) -> bool:
    """
    转换单个 URL

    Args:
        url: 网页 URL
        args: 命令行参数

    Returns:
        是否成功
    """
    print(f"\n{'='*60}")
    print(f"正在转换: {url}")
    print('='*60)

    # 1. 获取网页
    fetcher = WebFetcher(timeout=args.timeout)
    success, metadata, error = fetcher.fetch_with_metadata(url)

    if not success:
        print(f"[X] 获取失败: {error}")
        return False

    html = metadata["html"]
    final_url = metadata["final_url"]
    print(f"[OK] 页面获取成功 (状态码: {metadata['status_code']}, 长度: {len(html)} 字符)")

    # 2. 解析 HTML
    parser = HTMLParser()
    soup = parser.parse(html)

    # 清理 HTML
    parser.clean_html(soup)

    # 处理相对 URL
    parser.process_relative_urls(soup, final_url)

    # 3. 提取信息
    # 标题提取
    title = parser.extract_title(soup)
    print(f"[OK] 标题: {title}")

    metadata_info = parser.extract_metadata(soup, final_url)

    # 4. 转换 Markdown
    converter = MarkdownConverter()
    main_content = parser.extract_main_content(soup)

    if main_content:
        # 移除与标题重复的 h1（通常内容区域的 h1 就是页面标题）
        for h1 in main_content.find_all("h1", recursive=True):
            h1.decompose()
        markdown = converter.convert(main_content, title, final_url, metadata_info)
        markdown = clean_whitespace(markdown)
    else:
        markdown = converter.convert(soup, title, final_url, metadata_info)
        markdown = clean_whitespace(markdown)

    # 5. 保存文件
    output_name = args.name if args.name else generate_filename(title, final_url)
    output_path = os.path.join(args.output, f"{output_name}.md")

    # 确保输出目录存在
    if not ensure_directory(args.output):
        print(f"[X] 无法创建输出目录: {args.output}")
        return False

    # 如果文件已存在，添加序号
    if os.path.exists(output_path) and not args.name:
        counter = 1
        while os.path.exists(output_path):
            output_path = os.path.join(args.output, f"{output_name}_{counter}.md")
            counter += 1

    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown)

        file_size = os.path.getsize(output_path)
        print(f"[OK] 已保存到: {output_path}")
        print(f"     文件大小: {file_size} 字节")
        return True

    except IOError as e:
        print(f"[X] 保存文件失败: {e}")
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        prog="web2md",
        description="将网页 URL 转换为 Markdown 格式",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  web2md https://example.com
  web2md https://example.com -o ./output
  web2md https://example.com -n my-file
  web2md url1.txt -o ./docs

支持批量转换，将多个 URL 写入文件，每行一个 URL。
        """
    )

    parser.add_argument(
        "url",
        nargs="+",
        help="网页 URL 或包含 URL 的文件路径"
    )

    parser.add_argument(
        "-o", "--output",
        default=".",
        help="输出目录 (默认: 当前目录)"
    )

    parser.add_argument(
        "-n", "--name",
        help="自定义输出文件名 (不含扩展名)"
    )

    parser.add_argument(
        "-t", "--timeout",
        type=int,
        default=30,
        help="请求超时时间，单位秒 (默认: 30)"
    )

    parser.add_argument(
        "--version",
        action="version",
        version="web2md 0.1.0"
    )

    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="显示详细输出"
    )

    args = parser.parse_args()

    # 收集所有 URL
    urls = []
    for url_arg in args.url:
        if os.path.isfile(url_arg):
            # 从文件读取 URL
            try:
                with open(url_arg, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            urls.append(line)
            except IOError as e:
                print(f"[X] 读取文件失败: {url_arg} - {e}")
                sys.exit(1)
        else:
            urls.append(url_arg)

    if not urls:
        print("[X] 没有找到有效的 URL")
        sys.exit(1)

    print(f"准备转换 {len(urls)} 个 URL...")
    print(f"输出目录: {os.path.abspath(args.output)}")

    # 统计
    success_count = 0
    fail_count = 0

    # 转换每个 URL
    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}]", end="")

        # 单个 URL 不需要输出文件名（自动从标题生成）
        if len(urls) == 1:
            original_name = args.name
        else:
            args.name = None  # 批量转换时自动生成文件名

        if convert_url(url, args):
            success_count += 1
        else:
            fail_count += 1

    # 打印统计
    print(f"\n{'='*60}")
    print(f"转换完成!")
    print(f"  成功: {success_count}")
    print(f"  失败: {fail_count}")
    print(f"  总计: {len(urls)}")
    print('='*60)

    # 返回适当的退出码
    sys.exit(0 if fail_count == 0 else 1)


if __name__ == "__main__":
    main()