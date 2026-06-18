"""
工具函数模块 - 提供通用辅助函数
"""

import re
import os
import hashlib
from typing import Optional
from datetime import datetime


def sanitize_filename(title: str, max_length: int = 100) -> str:
    """
    清理标题为安全的文件名

    Args:
        title: 原始标题
        max_length: 最大长度

    Returns:
        安全的文件名（不含扩展名）
    """
    if not title:
        return "untitled"

    # 替换非法字符
    filename = re.sub(r'[<>:"/\\|?*]', '-', title)
    # 替换多个空格/连字符为单个连字符
    filename = re.sub(r'[\s_]+', '-', filename)
    # 移除开头和结尾的连字符
    filename = filename.strip('-')
    # 转为小写
    filename = filename.lower()
    # 截断
    if len(filename) > max_length:
        filename = filename[:max_length].rstrip('-')

    return filename or "untitled"


def generate_filename(title: str, url: str = "") -> str:
    """
    生成输出文件名

    Args:
        title: 页面标题
        url: 页面 URL

    Returns:
        文件名（不含扩展名）
    """
    if title and title != "Untitled":
        return sanitize_filename(title)

    if url:
        # 从 URL 提取标识
        from urllib.parse import urlparse
        parsed = urlparse(url)
        path = parsed.path.strip("/")
        if path:
            # 取路径最后一部分
            filename = path.split("/")[-1]
            if filename:
                # 移除扩展名
                name = os.path.splitext(filename)[0]
                if name:
                    return sanitize_filename(name)

        # 使用域名
        return sanitize_filename(parsed.netloc)

    return "untitled"


def get_timestamp() -> str:
    """
    获取当前时间戳（用于元数据）

    Returns:
        格式化的时间字符串
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_date_string() -> str:
    """
    获取当前日期字符串

    Returns:
        日期字符串 YYYY-MM-DD
    """
    return datetime.now().strftime("%Y-%m-%d")


def ensure_directory(path: str) -> bool:
    """
    确保目录存在，不存在则创建

    Args:
        path: 目录路径

    Returns:
        是否成功
    """
    try:
        os.makedirs(path, exist_ok=True)
        return True
    except OSError as e:
        print(f"创建目录失败: {path} - {e}")
        return False


def calculate_file_hash(content: str) -> str:
    """
    计算内容的 MD5 哈希

    Args:
        content: 内容字符串

    Returns:
        32位 MD5 哈希
    """
    return hashlib.md5(content.encode("utf-8")).hexdigest()


def clean_whitespace(text: str) -> str:
    """
    清理多余空白

    Args:
        text: 原始文本

    Returns:
        清理后的文本
    """
    if not text:
        return ""

    # 合并多个空行为一个
    text = re.sub(r'\n{3,}', '\n\n', text)
    # 移除行首行尾空白
    lines = [line.strip() for line in text.split('\n')]
    # 移除开头和结尾的空行
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()

    return '\n'.join(lines)


def extract_domain(url: str) -> Optional[str]:
    """
    从 URL 提取域名

    Args:
        url: URL 字符串

    Returns:
        域名或 None
    """
    from urllib.parse import urlparse
    try:
        parsed = urlparse(url)
        return parsed.netloc
    except Exception:
        return None


def normalize_url(url: str) -> str:
    """
    规范化 URL（移除 fragment 等）

    Args:
        url: 原始 URL

    Returns:
        规范化后的 URL
    """
    from urllib.parse import urlparse, urlunparse
    try:
        parsed = urlparse(url)
        # 移除 fragment
        return urlunparse((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.params,
            parsed.query,
            ''  # 移除 fragment
        ))
    except Exception:
        return url


def truncate_text(text: str, max_length: int = 200,
                  suffix: str = "...") -> str:
    """
    截断文本

    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 截断后缀

    Returns:
        截断后的文本
    """
    if not text or len(text) <= max_length:
        return text

    # 在单词边界截断
    truncated = text[:max_length - len(suffix)]
    last_space = truncated.rfind(' ')
    if last_space > max_length * 0.5:  # 如果可以在前半部分找到空格
        truncated = truncated[:last_space]

    return truncated + suffix


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小

    Args:
        size_bytes: 字节数

    Returns:
        格式化的大小字符串
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def is_valid_url(url: str) -> bool:
    """
    检查是否为有效的 HTTP/HTTPS URL

    Args:
        url: URL 字符串

    Returns:
        是否有效
    """
    from urllib.parse import urlparse
    try:
        parsed = urlparse(url)
        return bool(parsed.scheme in ('http', 'https') and parsed.netloc)
    except Exception:
        return False


class ProgressIndicator:
    """简单的进度指示器"""

    def __init__(self, total: int, description: str = "Processing"):
        """
        初始化进度指示器

        Args:
            total: 总数
            description: 描述
        """
        self.total = total
        self.current = 0
        self.description = description

    def update(self, increment: int = 1):
        """更新进度"""
        self.current += increment
        percentage = (self.current / self.total) * 100 if self.total > 0 else 100
        print(f"\r{self.description}: {self.current}/{self.total} ({percentage:.1f}%)", end="")

    def finish(self):
        """完成"""
        print()  # 换行


if __name__ == "__main__":
    # 测试工具函数
    print("Testing sanitize_filename:")
    print(sanitize_filename("Hello World! #1"))
    print(sanitize_filename("Test  /\\:*?\"<>|  File"))
    print()

    print("Testing generate_filename:")
    print(generate_filename("Test Title", ""))
    print(generate_filename("Test Title", "https://example.com/path/article"))
    print()

    print("Testing is_valid_url:")
    print(is_valid_url("https://example.com"))
    print(is_valid_url("not-a-url"))
    print()