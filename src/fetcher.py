"""
网页获取模块 - 使用 Scrapling 库获取网页内容

Scrapling 是一个自适应网页抓取框架：
- 支持 TLS 指纹模拟，可绕过部分反爬
- 支持 JavaScript 渲染（DynamicFetcher）
- 支持隐身模式（StealthyFetcher）
- 性能比 requests + BeautifulSoup 快数百倍
"""

from typing import Optional, Dict, Tuple
from urllib.parse import urlparse
import time
import warnings

# 尝试导入 scrapling
try:
    from scrapling import fetchers as scrapling_fetchers
    # 检查可用的 Fetcher 类
    if hasattr(scrapling_fetchers, 'Fetcher'):
        SCRAPLING_AVAILABLE = True
        # 延迟导入具体的类
        Fetcher = scrapling_fetchers.Fetcher
        StealthyFetcher = scrapling_fetchers.StealthyFetcher
        DynamicFetcher = scrapling_fetchers.DynamicFetcher
    else:
        SCRAPLING_AVAILABLE = False
except ImportError as e:
    SCRAPLING_AVAILABLE = False
    warnings.warn(
        f"scrapling 导入失败: {e}\n"
        "安装命令: pip install scrapling\n"
        "完整安装（包含浏览器驱动）: pip install 'scrapling[fetchers]' && scrapling install"
    )

# 备用方案：requests
if not SCRAPLING_AVAILABLE:
    import requests


class WebFetcher:
    """网页获取器 - 使用 Scrapling 库"""

    def __init__(self, timeout: int = 30, retry_times: int = 3, retry_delay: float = 1.0,
                 use_stealth: bool = False, use_dynamic: bool = False,
                 impersonate: str = "chrome"):
        """
        初始化网页获取器

        Args:
            timeout: 请求超时时间（秒）
            retry_times: 重试次数
            retry_delay: 重试间隔（秒）
            use_stealth: 是否使用隐身模式（绕过反爬）
            use_dynamic: 是否使用动态抓取（支持 JavaScript）
            impersonate: 模拟的浏览器类型 ('chrome', 'firefox', 'safari', 'edge')
        """
        self.timeout = timeout
        self.retry_times = retry_times
        self.retry_delay = retry_delay
        self.use_stealth = use_stealth
        self.use_dynamic = use_dynamic
        self.impersonate = impersonate

        if SCRAPLING_AVAILABLE:
            self._setup_fetcher()
        else:
            self._setup_requests_fallback()

    def _setup_fetcher(self):
        """设置 Scrapling Fetcher"""
        self._fetcher_type = None

        if self.use_dynamic:
            self._fetcher_type = "dynamic"
        elif self.use_stealth:
            self._fetcher_type = "stealthy"
        else:
            self._fetcher_type = "basic"

    def _setup_requests_fallback(self):
        """设置 requests 备用方案"""
        self.headers: Dict[str, str] = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,"
                      "image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0",
        }

    def validate_url(self, url: str) -> Tuple[bool, Optional[str]]:
        """
        验证 URL 格式

        Args:
            url: 待验证的 URL

        Returns:
            (是否有效, 错误信息)
        """
        try:
            result = urlparse(url)
            if not all([result.scheme, result.netloc]):
                return False, "URL 格式无效，请检查是否包含 http:// 或 https://"
            if result.scheme not in ("http", "https"):
                return False, "仅支持 http 和 https 协议"
            return True, None
        except Exception as e:
            return False, f"URL 解析错误: {str(e)}"

    def _fetch_with_scrapling(self, url: str) -> Tuple[bool, Optional[Dict], Optional[str]]:
        """
        使用 Scrapling 获取网页

        Args:
            url: 网页 URL

        Returns:
            (是否成功, {html, status_code, final_url}, 错误信息)
        """
        last_error = None

        for attempt in range(self.retry_times):
            try:
                if self._fetcher_type == "dynamic":
                    # DynamicFetcher - 支持 JavaScript 渲染
                    response = DynamicFetcher.fetch(
                        url,
                        timeout=self.timeout,
                        wait_until="network_idle"
                    )
                elif self._fetcher_type == "stealthy":
                    # StealthyFetcher - 隐身模式绕过反爬
                    response = StealthyFetcher.fetch(
                        url,
                        headless=True,
                        network_idle=True,
                        impersonate=self.impersonate
                    )
                else:
                    # 基础 Fetcher - 快速 HTTP 请求
                    response = Fetcher.get(
                        url,
                        timeout=self.timeout,
                        impersonate=self.impersonate
                    )

                # 获取 HTML 内容
                body = response.body
                if isinstance(body, bytes):
                    html_content = body.decode(response.encoding or 'utf-8', errors='replace')
                else:
                    html_content = str(body) if body else ""

                return True, {
                    "html": html_content,
                    "status_code": 200,
                    "final_url": url,
                    "encoding": response.encoding or "utf-8",
                    "fetcher_type": self._fetcher_type,
                    "scrapling_response": response
                }, None

            except Exception as e:
                last_error = str(e)

                # 如果是最后一次尝试，尝试降级
                if attempt == self.retry_times - 1 and not SCRAPLING_AVAILABLE:
                    return self._fetch_with_requests(url)

                time.sleep(self.retry_delay)

        return False, None, f"获取失败: {last_error}"

    def _fetch_with_requests(self, url: str) -> Tuple[bool, Optional[Dict], Optional[str]]:
        """
        使用 requests 备用获取

        Args:
            url: 网页 URL

        Returns:
            (是否成功, {html, status_code, final_url}, 错误信息)
        """
        last_error = None

        for attempt in range(self.retry_times):
            try:
                response = requests.get(
                    url,
                    headers=self.headers,
                    timeout=self.timeout,
                    allow_redirects=True
                )
                response.raise_for_status()

                encoding = response.apparent_encoding or "utf-8"
                try:
                    content = response.content.decode(encoding)
                except UnicodeDecodeError:
                    content = response.content.decode("utf-8", errors="replace")

                return True, {
                    "html": content,
                    "status_code": response.status_code,
                    "final_url": response.url,
                    "encoding": encoding,
                    "fetcher_type": "requests"
                }, None

            except requests.exceptions.RequestException as e:
                last_error = str(e)
                if attempt < self.retry_times - 1:
                    time.sleep(self.retry_delay)

        return False, None, f"获取失败: {last_error}"

    def fetch(self, url: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        获取网页内容（带重试机制）

        Args:
            url: 网页 URL

        Returns:
            (是否成功, HTML内容, 错误信息)
        """
        is_valid, error = self.validate_url(url)
        if not is_valid:
            return False, None, error

        if SCRAPLING_AVAILABLE:
            success, result, error = self._fetch_with_scrapling(url)
        else:
            success, result, error = self._fetch_with_requests(url)

        if success:
            return True, result["html"], None
        return False, None, error

    def fetch_with_metadata(self, url: str) -> Tuple[bool, Optional[Dict], Optional[str]]:
        """
        获取网页内容及元数据

        Args:
            url: 网页 URL

        Returns:
            (是否成功, {html, status_code, final_url, ...}, 错误信息)
        """
        is_valid, error = self.validate_url(url)
        if not is_valid:
            return False, None, error

        if SCRAPLING_AVAILABLE:
            return self._fetch_with_scrapling(url)
        else:
            return self._fetch_with_requests(url)

    @classmethod
    def create_stealth_fetcher(cls, **kwargs) -> "WebFetcher":
        """
        工厂方法：创建隐身模式获取器（绕过反爬）

        适用于需要绕过 Cloudflare 等反爬机制的网站
        """
        return cls(use_stealth=True, **kwargs)

    @classmethod
    def create_dynamic_fetcher(cls, **kwargs) -> "WebFetcher":
        """
        工厂方法：创建动态获取器（支持 JavaScript）

        适用于 SPA 或需要 JavaScript 渲染的页面
        """
        return cls(use_dynamic=True, **kwargs)


class ZhihuFetcher(WebFetcher):
    """知乎专用获取器 - 自动处理知乎的反爬机制"""

    def __init__(self, timeout: int = 60, **kwargs):
        # 知乎需要较长的超时时间和隐身模式
        kwargs.setdefault("use_stealth", True)
        kwargs.setdefault("impersonate", "chrome")
        super().__init__(timeout=timeout, retry_times=3, **kwargs)

    def _setup_fetcher(self):
        """知乎专用设置"""
        self._fetcher_type = "stealthy"


if __name__ == "__main__":
    # 测试
    print("Testing WebFetcher...")

    # 基础测试
    fetcher = WebFetcher()
    success, content, error = fetcher.fetch("https://example.com")
    if success:
        print(f"[OK] Basic fetch: {len(content)} chars")
    else:
        print(f"[X] Basic fetch failed: {error}")

    # 隐身模式测试
    if SCRAPLING_AVAILABLE:
        stealth = WebFetcher.create_stealth_fetcher()
        success, content, error = stealth.fetch("https://httpbin.org/html")
        if success:
            print(f"[OK] Stealth fetch: {len(content)} chars")
        else:
            print(f"[X] Stealth fetch failed: {error}")

        print(f"\nScrapling version: {Fetcher.__module__}")
    else:
        print("\nUsing requests fallback (scrapling not installed)")