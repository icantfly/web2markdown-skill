# Web2Markdown API Reference

## convert_url_to_markdown(url, timeout=30)

将网页 URL 转换为 Markdown。

### 参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| url | str | 必需 | 网页 URL |
| timeout | int | 30 | 请求超时时间（秒） |

### 返回值

```python
{
    "success": bool,      # 是否成功
    "markdown": str,      # Markdown 内容
    "title": str,         # 页面标题
    "url": str,           # 最终 URL（处理重定向后）
    "word_count": int,    # 字数统计
    "char_count": int,    # 字符数
    "error": str          # 错误信息（失败时）
}
```

### 示例

```python
from web2md import convert_url_to_markdown

result = convert_url_to_markdown("https://example.com")
if result["success"]:
    print(result["markdown"])
    print(f"Word count: {result['word_count']}")
```

---

## HTMLParser 类

### 方法

#### parse(html: str) -> BeautifulSoup
解析 HTML 字符串。

#### clean_html(soup: BeautifulSoup)
移除无关内容（广告、导航等）。

#### extract_title(soup: BeautifulSoup) -> str
提取页面标题。

#### extract_main_content(soup: BeautifulSoup) -> BeautifulSoup
提取主要内容区域。

#### extract_metadata(soup: BeautifulSoup, base_url: str) -> dict
提取页面元数据（描述、作者、发布时间等）。

#### process_relative_urls(soup: BeautifulSoup, base_url: str)
将相对 URL 转换为绝对 URL。

---

## MarkdownConverter 类

### 方法

#### convert(soup: BeautifulSoup, title: str, url: str, metadata: dict) -> str
将 BeautifulSoup 对象转换为 Markdown。

#### convert_to_markdown(html: str, title: str, url: str, metadata: dict) -> str
将 HTML 字符串直接转换为 Markdown。

---

## WebFetcher 类

### 构造参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| timeout | int | 30 | 请求超时时间（秒） |
| retry_times | int | 3 | 重试次数 |
| retry_delay | float | 1.0 | 重试间隔（秒） |

### 方法

#### fetch(url: str) -> Tuple[bool, str, str]
获取网页内容。

#### fetch_with_metadata(url: str) -> Tuple[bool, dict, str]
获取网页内容及元数据。