"""
Markdown 转换模块 - 负责将 HTML 转换为 Markdown 格式
"""

from bs4 import BeautifulSoup, NavigableString, Comment
from typing import Optional, List, Dict, Tuple
import html
import re


class MarkdownConverter:
    """HTML 到 Markdown 的转换器"""

    def __init__(self):
        """初始化转换器"""
        self._setup_conversion_rules()

    def _setup_conversion_rules(self):
        """设置转换规则"""
        # 内联元素映射
        self.inline_tags = {
            "strong": "**{text}**",
            "b": "**{text}**",
            "em": "*{text}*",
            "i": "*{text}*",
            "u": "<u>{text}</u>",
            "s": "~~{text}~~",
            "del": "~~{text}~~",
            "code": "`{text}`",
            "kbd": "<kbd>{text}</kbd>",
            "sup": "<sup>{text}</sup>",
            "sub": "<sub>{text}</sub>",
            "mark": "=={text}==",
            "abbr": "<abbr title=\"{title}\">{text}</abbr>",
        }

        # 标题级别对应的 Markdown 符号数量
        self.heading_markers = ["#", "##", "###", "####", "#####", "######"]

    def convert(self, soup: BeautifulSoup, title: str = "",
                url: str = "", metadata: Optional[Dict] = None) -> str:
        """
        将 HTML 转换为 Markdown

        Args:
            soup: BeautifulSoup 对象
            title: 页面标题
            url: 页面 URL
            metadata: 页面元数据

        Returns:
            Markdown 格式的字符串
        """
        # 添加元数据头部
        result = self._build_frontmatter(title, url, metadata)

        # 转换正文内容
        content = self._convert_element(soup)
        result += content

        return result

    def _build_frontmatter(self, title: str, url: str,
                           metadata: Optional[Dict] = None) -> str:
        """
        构建 Markdown 头部元数据

        Args:
            title: 标题
            url: URL
            metadata: 其他元数据

        Returns:
            Markdown 头部字符串
        """
        lines = []

        if title:
            lines.append(f"# {title}")
            lines.append("")

        if url:
            lines.append(f"> Source: {url}")
            lines.append("")

        if metadata:
            if metadata.get("description"):
                lines.append(f"> {metadata['description']}")
                lines.append("")
            if metadata.get("author"):
                lines.append(f"> Author: {metadata['author']}")
            if metadata.get("published"):
                lines.append(f"> Published: {metadata['published']}")
            if metadata.get("site_name"):
                lines.append(f"> Site: {metadata['site_name']}")
            if metadata.get("author") or metadata.get("published") or metadata.get("site_name"):
                lines.append("")

        if lines and lines[-1] != "":
            lines.append("")

        return "\n".join(lines)

    def _convert_element(self, element) -> str:
        """
        递归转换单个元素

        Args:
            element: BeautifulSoup 元素

        Returns:
            Markdown 字符串
        """
        if isinstance(element, (str, NavigableString)):
            if isinstance(element, Comment):
                return ""
            text = str(element)
            # 转义特殊 Markdown 字符（但保留代码块内外的适当格式）
            return self._escape_markdown(text)

        # 处理不同标签
        tag_name = element.name if hasattr(element, 'name') else None

        if tag_name is None:
            # 可能是 NavigableString
            return ""

        # 块级元素
        if tag_name in ("p", "div"):
            return self._convert_paragraph(element)
        elif tag_name in ("h1", "h2", "h3", "h4", "h5", "h6"):
            return self._convert_heading(element)
        elif tag_name == "blockquote":
            return self._convert_blockquote(element)
        elif tag_name in ("ul", "ol"):
            return self._convert_list(element)
        elif tag_name == "pre":
            return self._convert_code_block(element)
        elif tag_name == "table":
            return self._convert_table(element)
        elif tag_name == "hr":
            return "\n---\n"
        elif tag_name == "br":
            return "\n"
        elif tag_name == "img":
            return self._convert_image(element)
        elif tag_name == "a":
            return self._convert_link(element)
        elif tag_name in self.inline_tags:
            return self._convert_inline(element, tag_name)
        else:
            # 其他标签，递归处理子元素
            children_text = []
            for child in element.children:
                child_text = self._convert_element(child)
                if child_text:
                    children_text.append(child_text)
            return "\n".join(children_text)

    def _escape_markdown(self, text: str) -> str:
        """
        转义 Markdown 特殊字符

        Args:
            text: 原始文本

        Returns:
            转义后的文本
        """
        if not text:
            return ""

        # 只转义行首的特殊字符
        text = re.sub(r'^([#\[\]])', r'\\\1', text)
        # 转义链接语法中的字符（但保留 URL）
        return text

    def _convert_paragraph(self, element) -> str:
        """
        转换段落

        Args:
            element: p 或 div 元素

        Returns:
            Markdown 段落
        """
        children = list(element.children)
        if not children:
            return ""

        content = []
        for child in children:
            child_text = self._convert_element(child)
            if child_text:
                # 检查子元素是否是块级元素（如果是，直接追加，不加空格）
                if hasattr(child, 'name') and child.name in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6',
                                                              'ul', 'ol', 'pre', 'table',
                                                              'blockquote', 'div'):
                    content.append(child_text.strip())
                else:
                    content.append(child_text)

        if content:
            text = " ".join(content)
            # 移除多余空白
            text = re.sub(r'\s+', ' ', text).strip()
            if text:
                return f"{text}\n"
        return ""

    def _convert_heading(self, element) -> str:
        """
        转换标题

        Args:
            element: h1-h6 元素

        Returns:
            Markdown 标题
        """
        level = int(element.name[1])  # h1 -> 1, h2 -> 2, etc.
        level = min(level, 6)  # 最大到 6

        text = element.get_text().strip()
        if not text:
            return ""

        marker = "#" * level
        return f"{marker} {text}\n\n"

    def _convert_blockquote(self, element) -> str:
        """
        转换引用块

        Args:
            element: blockquote 元素

        Returns:
            Markdown 引用块
        """
        content = []
        for child in element.children:
            child_text = self._convert_element(child)
            if child_text:
                # 每行添加 > 前缀
                lines = child_text.strip().split("\n")
                for line in lines:
                    if line:
                        content.append(f"> {line}")

        if content:
            return "\n".join(content) + "\n\n"
        return ""

    def _convert_list(self, element, level: int = 0) -> str:
        """
        转换列表

        Args:
            element: ul 或 ol 元素
            level: 嵌套层级

        Returns:
            Markdown 列表
        """
        is_ordered = element.name == "ol"
        indent = "  " * level
        items = []

        for li in element.find_all("li", recursive=False):
            # 获取列表项内容
            content_parts = []
            for child in li.children:
                child_text = self._convert_element(child)
                if child_text:
                    if child.name in ("ul", "ol"):
                        # 嵌套列表
                        content_parts.append(self._convert_list(child, level + 1))
                    else:
                        content_parts.append(child_text.strip())

            content = " ".join(content_parts).strip()
            if content:
                marker = "1." if is_ordered else "-"
                items.append(f"{indent}{marker} {content}")

        if items:
            return "\n".join(items) + "\n\n"
        return ""

    def _convert_code_block(self, element) -> str:
        """
        转换代码块

        Args:
            element: pre 元素

        Returns:
            Markdown 代码块
        """
        code = element.find("code")
        if not code:
            code = element

        # 检测语言
        language = ""
        if code.get("class"):
            for cls in code.get("class", []):
                if cls.startswith("language-"):
                    language = cls[9:]
                    break
                elif cls.startswith("lang-"):
                    language = cls[5:]
                    break

        # 获取代码内容
        code_text = code.get_text()

        # 清理代码缩进
        lines = code_text.split("\n")
        if len(lines) > 1:
            # 找出最小缩进
            min_indent = float('inf')
            for line in lines:
                if line.strip():
                    indent = len(line) - len(line.lstrip())
                    min_indent = min(min_indent, indent)
            if min_indent != float('inf') and min_indent > 0:
                lines = [line[min_indent:] if len(line) >= min_indent else line for line in lines]

        code_text = "\n".join(lines).rstrip("\n")

        # 转义代码块内的 markdown 语法
        # 只转义结束标记
        code_text = code_text.replace("```", "\\```")

        return f"```{language}\n{code_text}\n```\n\n"

    def _convert_table(self, element) -> str:
        """
        转换表格

        Args:
            element: table 元素

        Returns:
            Markdown 表格
        """
        rows = []
        header_row = None
        body_rows = []

        # 获取所有行
        all_rows = element.find_all("tr")

        for i, tr in enumerate(all_rows):
            cells = []

            # 检查是否是表头行
            is_header = tr.find_parent("thead") is not None
            if not is_header and i == 0 and tr.find_all(["th"]):
                is_header = True

            for cell in tr.find_all(["td", "th"]):
                cell_text = cell.get_text().strip()
                # 处理单元格内的换行
                cell_text = cell_text.replace("\n", "<br>")
                cells.append(cell_text)

            if cells:
                if is_header or header_row is None:
                    header_row = cells
                else:
                    body_rows.append(cells)

        if not header_row:
            return ""

        # 构建 Markdown 表格
        # 表头
        rows.append("| " + " | ".join(header_row) + " |")

        # 分隔行
        col_count = len(header_row)
        rows.append("| " + " | ".join(["---"] * col_count) + " |")

        # 数据行
        for row in body_rows:
            # 如果行数少于列数，补齐
            while len(row) < col_count:
                row.append("")
            row = row[:col_count]  # 截断多余列
            rows.append("| " + " | ".join(row) + " |")

        return "\n".join(rows) + "\n\n"

    def _convert_image(self, element) -> str:
        """
        转换图片

        Args:
            element: img 元素

        Returns:
            Markdown 图片语法
        """
        src = element.get("src") or element.get("data-src")
        alt = element.get("alt", "")
        title = element.get("title", "")

        if not src:
            return ""

        if title:
            return f"![{alt}]({src} \"{title}\")"
        else:
            return f"![{alt}]({src})"

    def _convert_link(self, element) -> str:
        """
        转换链接

        Args:
            element: a 元素

        Returns:
            Markdown 链接语法
        """
        href = element.get("href", "")
        text = element.get_text().strip()

        if not href:
            return text

        if not text:
            return href

        # 跳过锚点链接
        if href.startswith("#"):
            return text

        # 跳过mailto链接（保留纯文本）
        if href.startswith("mailto:"):
            return text

        return f"[{text}]({href})"

    def _convert_inline(self, element, tag_name: str) -> str:
        """
        转换内联元素

        Args:
            element: 元素
            tag_name: 标签名

        Returns:
            Markdown 格式文本
        """
        template = self.inline_tags.get(tag_name, "{text}")
        text = element.get_text()

        if tag_name == "abbr":
            title = element.get("title", "")
            return template.format(text=text, title=title)
        else:
            return template.format(text=text)

    def convert_to_markdown(self, html: str, title: str = "",
                            url: str = "", metadata: Optional[Dict] = None) -> str:
        """
        将 HTML 字符串直接转换为 Markdown

        Args:
            html: HTML 字符串
            title: 页面标题
            url: 页面 URL
            metadata: 元数据

        Returns:
            Markdown 字符串
        """
        from .parser import HTMLParser

        parser = HTMLParser()
        soup = parser.parse(html)
        parser.clean_html(soup)

        # 处理相对 URL
        if url:
            parser.process_relative_urls(soup, url)

        return self.convert(soup, title, url, metadata)


if __name__ == "__main__":
    # 简单测试
    test_html = """
    <html>
    <body>
        <h1>Test Document</h1>
        <p>This is a <strong>bold</strong> and <em>italic</em> paragraph.</p>
        <h2>Code Example</h2>
        <pre><code class="language-python">def hello():
            print("Hello, World!")</code></pre>
        <h2>List</h2>
        <ul>
            <li>Item 1</li>
            <li>Item 2</li>
        </ul>
        <h2>Table</h2>
        <table>
            <tr><th>Name</th><th>Value</th></tr>
            <tr><td>A</td><td>1</td></tr>
            <tr><td>B</td><td>2</td></tr>
        </table>
        <blockquote>This is a quote.</blockquote>
        <p><a href="https://example.com">Example Link</a></p>
        <img src="image.png" alt="An image">
    </body>
    </html>
    """

    converter = MarkdownConverter()
    markdown = converter.convert_to_markdown(test_html, "Test", "https://example.com")
    print(markdown)