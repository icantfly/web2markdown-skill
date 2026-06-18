"""
HTML 解析模块 - 负责解析 HTML 并提取主要内容
"""

from bs4 import BeautifulSoup, NavigableString, Comment
from typing import Optional, Dict, List, Tuple
from urllib.parse import urljoin


class HTMLParser:
    """HTML 解析器"""

    # 需要移除的标签（广告、导航等无关内容）
    REMOVE_TAGS = [
        "script", "style", "nav", "header", "footer", "aside",
        "noscript", "iframe", "form", "button", "input",
        "meta", "link", "svg", "canvas", "video", "audio",
        "head", "title", "area", "base", "col", "embed",
    ]

    # 需要移除的 class/id 模式
    REMOVE_PATTERNS = [
        "nav", "menu", "sidebar", "footer", "header", "banner",
        "advertisement", "ad-", "ads-", "social", "share", "comment",
        "related", "recommended", "popup", "modal", "cookie",
        "popup", "sidebar", "widget", "breadcrumb", "pagination",
    ]

    def __init__(self):
        """初始化解析器"""
        pass

    def parse(self, html: str) -> BeautifulSoup:
        """
        解析 HTML 字符串

        Args:
            html: HTML 字符串

        Returns:
            BeautifulSoup 对象
        """
        return BeautifulSoup(html, "lxml")

    def clean_html(self, soup: BeautifulSoup) -> None:
        """
        清理 HTML：移除无关标签和内容

        Args:
            soup: BeautifulSoup 对象（原地修改）
        """
        # 移除特定标签
        for tag_name in self.REMOVE_TAGS:
            for tag in soup.find_all(tag_name):
                tag.decompose()

        # 移除注释
        for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
            comment.extract()

        # 移除带有特定 class/id 的元素
        for tag in soup.find_all(True):
            # 跳过无效元素
            if tag is None:
                continue
            if not hasattr(tag, 'name') or tag.name is None:
                continue
            if not hasattr(tag, 'attrs') or tag.attrs is None:
                continue

            # 安全地获取属性
            try:
                classes = tag.get("class") or []
                class_str = " ".join(classes).lower() if classes else ""

                tag_id = (tag.get("id") or "").lower()
            except (AttributeError, TypeError):
                continue

            # 检查是否匹配移除模式
            should_remove = False
            for pattern in self.REMOVE_PATTERNS:
                if pattern in class_str or pattern in tag_id:
                    should_remove = True
                    break

            if should_remove:
                tag.decompose()

    def extract_title(self, soup: BeautifulSoup) -> str:
        """
        提取页面标题

        Args:
            soup: BeautifulSoup 对象

        Returns:
            标题文本
        """
        # 尝试多种方式获取标题
        # 1. og:title
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            return og_title["content"].strip()

        # 2. h1 标签
        h1 = soup.find("h1")
        if h1:
            return h1.get_text().strip()

        # 3. title 标签
        title = soup.find("title")
        if title:
            return title.get_text().strip()

        return "Untitled"

    def extract_main_content(self, soup: BeautifulSoup) -> Optional[BeautifulSoup]:
        """
        提取主要内容区域

        Args:
            soup: BeautifulSoup 对象

        Returns:
            主要内容区域的 BeautifulSoup 对象
        """
        # 尝试查找常见的内容容器
        content_selectors = [
            # 语义化标签
            {"tag": "article"},
            {"tag": "main"},
            {"tag": "div", "class": "content"},
            {"tag": "div", "class": "article"},
            {"tag": "div", "class": "post"},
            {"tag": "div", "class": "entry"},
            {"tag": "div", "class": "post-content"},
            {"tag": "div", "class": "article-content"},
            {"tag": "div", "class": "markdown-body"},
            {"tag": "div", "class": "article-body"},
            # 常见 class 模式
            {"tag": "div", "class": "content-body"},
            {"tag": "div", "class": "main-content"},
            {"tag": "div", "class": "blog-content"},
        ]

        for selector in content_selectors:
            element = soup.find(**selector)
            if element and len(element.get_text().strip()) > 200:
                return element

        # GitHub 特定选择器
        github_selectors = [
            {"tag": "div", "class": "repository-content"},
            {"tag": "div", "class": "file-content"},
            {"tag": "div", "class": "markdown-body"},
            {"tag": "main", "id": "js-repo-pjax-container"},
            {"tag": "div", "class": "Box-body"},
        ]

        for selector in github_selectors:
            element = soup.find(**selector)
            if element:
                text_len = len(element.get_text().strip())
                if text_len > 100:
                    return element

        # 如果没找到，返回 body
        body = soup.find("body")
        if body:
            return body

        return soup

    def extract_metadata(self, soup: BeautifulSoup, base_url: str) -> Dict[str, str]:
        """
        提取页面元数据

        Args:
            soup: BeautifulSoup 对象
            base_url: 基础 URL（用于处理相对路径）

        Returns:
            元数据字典
        """
        metadata = {}

        # 描述
        meta_desc = soup.find("meta", attrs={"name": "description"}) or \
                    soup.find("meta", property="og:description")
        if meta_desc and meta_desc.get("content"):
            metadata["description"] = meta_desc["content"].strip()

        # 作者
        meta_author = soup.find("meta", attrs={"name": "author"})
        if meta_author and meta_author.get("content"):
            metadata["author"] = meta_author["content"].strip()

        # 发布时间
        meta_time = soup.find("meta", property="article:published_time") or \
                    soup.find("time")
        if meta_time:
            if meta_time.name == "meta":
                metadata["published"] = meta_time.get("content", "").strip()
            elif meta_time.get("datetime"):
                metadata["published"] = meta_time["datetime"].strip()
            elif meta_time.get_text().strip():
                metadata["published"] = meta_time.get_text().strip()

        # 网站名称
        og_site = soup.find("meta", property="og:site_name")
        if og_site and og_site.get("content"):
            metadata["site_name"] = og_site["content"].strip()

        return metadata

    def process_relative_urls(self, soup: BeautifulSoup, base_url: str) -> None:
        """
        将相对 URL 转换为绝对 URL

        Args:
            soup: BeautifulSoup 对象
            base_url: 基础 URL
        """
        # 处理图片
        for img in soup.find_all("img"):
            src = img.get("src") or img.get("data-src")
            if src:
                img["src"] = urljoin(base_url, src)

        # 处理链接
        for a in soup.find_all("a"):
            href = a.get("href")
            if href:
                a["href"] = urljoin(base_url, href)

        # 处理 src 属性（iframe, video 等）
        for tag in soup.find_all(True):
            if tag.name in ("iframe", "video", "source", "embed"):
                src = tag.get("src")
                if src:
                    tag["src"] = urljoin(base_url, src)

    def get_html_structure(self, soup: BeautifulSoup) -> str:
        """
        获取清理后的 HTML 结构（用于调试）

        Args:
            soup: BeautifulSoup 对象

        Returns:
            清理后的 HTML 字符串
        """
        return soup.prettify()

    def find_code_blocks(self, soup: BeautifulSoup) -> List[BeautifulSoup]:
        """
        查找所有代码块

        Args:
            soup: BeautifulSoup 对象

        Returns:
            代码块列表
        """
        code_blocks = []

        # 查找 pre > code 结构
        for pre in soup.find_all("pre"):
            code = pre.find("code")
            if code:
                code_blocks.append({
                    "element": pre,
                    "code": code,
                    "language": self._detect_code_language(code)
                })
            else:
                code_blocks.append({
                    "element": pre,
                    "code": pre,
                    "language": None
                })

        return code_blocks

    def _detect_code_language(self, code_element) -> Optional[str]:
        """
        检测代码语言

        Args:
            code_element: code 标签元素

        Returns:
            语言标识符
        """
        # 检查 class 属性中的语言标识
        classes = code_element.get("class", [])
        for cls in classes:
            if cls.startswith("language-"):
                return cls[9:]
            if cls.startswith("lang-"):
                return cls[5:]

        # 检查 data 属性
        if code_element.get("data-lang"):
            return code_element["data-lang"]

        # 检查父元素的 class
        parent = code_element.parent
        if parent:
            classes = parent.get("class", [])
            for cls in classes:
                if "highlight" in cls or "syntax" in cls:
                    return cls.split("-")[0] if "-" in cls else None

        return None

    def find_tables(self, soup: BeautifulSoup) -> List[BeautifulSoup]:
        """
        查找所有表格

        Args:
            soup: BeautifulSoup 对象

        Returns:
            表格元素列表
        """
        return soup.find_all("table")

    def find_images(self, soup: BeautifulSoup) -> List[Dict]:
        """
        查找所有图片

        Args:
            soup: BeautifulSoup 对象

        Returns:
            图片信息列表
        """
        images = []
        for img in soup.find_all("img"):
            src = img.get("src") or img.get("data-src")
            if src:
                images.append({
                    "src": src,
                    "alt": img.get("alt", ""),
                    "title": img.get("title", ""),
                })
        return images


if __name__ == "__main__":
    # 简单测试
    test_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test Page</title>
        <meta name="description" content="A test page">
    </head>
    <body>
        <nav class="navbar">Navigation</nav>
        <article>
            <h1>Main Title</h1>
            <p>This is a paragraph.</p>
            <pre><code class="language-python">print("Hello")</code></pre>
        </article>
        <footer class="footer">Footer</footer>
    </body>
    </html>
    """

    parser = HTMLParser()
    soup = parser.parse(test_html)
    parser.clean_html(soup)

    title = parser.extract_title(soup)
    print(f"Title: {title}")

    content = parser.extract_main_content(soup)
    print(f"Content: {content.get_text().strip() if content else 'None'}")