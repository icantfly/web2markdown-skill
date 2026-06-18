# Web to Markdown Skill - 规范文档

## 项目概述

- **项目名称**: web2markdown
- **项目类型**: Claude Code Skill (Python CLI 工具)
- **核心功能**: 将任意网页 URL 转换为干净的 Markdown 格式，支持隐身模式绕过反爬
- **目标用户**: 需要将网页内容保存为 Markdown 的用户

## 功能需求

### 核心功能

1. **HTML 提取与转换**
   - 支持提取网页标题 (h1-h6)
   - 支持提取正文段落 (p)
   - 支持代码块 (pre, code) - 保留语言标记
   - 支持表格 (table, tr, th, td)
   - 支持图片链接 (img → markdown image)
   - 支持链接 (a → markdown link)
   - 支持列表 (ul, ol, li)
   - 支持引用 (blockquote)
   - 支持删除无意义的广告和导航内容

2. **Markdown 输出**
   - 干净的 Markdown 格式
   - 保留代码块的语法高亮标记 (```python, ```js 等)
   - 图片使用原始 URL 或下载到本地
   - 元数据头部（标题、URL、来源）

3. **隐身模式 (stealthy-fetch)**
   - 使用 Scrapling StealthyFetcher
   - 绕过 Cloudflare、Turnstile 等反爬机制
   - TLS 指纹模拟
   - 支持 `--solve-cloudflare`、`--network-idle` 等选项
   - 支持 AI 优化模式 (`--ai-targeted`)

4. **文件保存**
   - 输出为 .md 文件
   - 文件名从标题生成（清理特殊字符）
   - 可指定输出目录

### 用户交互

1. **对话方式**（主要）
   - 用户提供 URL，自动转换
   - 指定隐身模式：`fetch <url> with stealthy-fetch`
   - 指定抓取选项

2. **命令行接口**
   - 支持单个 URL 转换: `python scripts/web2md.py <url>`
   - 支持批量转换（多个 URL）
   - 支持指定输出目录: `-o/--output DIR`
   - 支持自定义文件名: `-n/--name NAME`

3. **Scrapling CLI**
   ```bash
   scrapling extract stealthy-fetch <url> <output>
   ```

### 配置选项

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--timeout` | 请求超时（毫秒） | 30000 |
| `--network-idle` | 等待网络空闲 | false |
| `--solve-cloudflare` | 解决 Cloudflare 挑战 | false |
| `--ai-targeted` | AI 优化模式 | false |
| `--css-selector` | CSS 选择器 | - |
| `--block-ads` | 屏蔽广告 | false |
| `--proxy` | 代理地址 | - |

## 技术方案

### 依赖库

- **scrapling** - 自适应网页抓取框架（核心）
- **beautifulsoup4** (bs4) - HTML 解析
- **lxml** - XML/HTML 解析器

### 项目结构

```
web2markdown-skill/
├── SPEC.md              # 本文档
├── README.md            # 用户文档
├── SKILL.md             # Claude Skill 定义
├── .gitignore           # Git 忽略文件
├── requirements.txt     # Python 依赖
├── scripts/
│   ├── web2md.py        # 主入口脚本
│   ├── fetch_page.py    # 网页获取脚本
│   └── convert_to_md.py # HTML转Markdown脚本
├── src/
│   ├── __init__.py
│   ├── main.py          # CLI 入口
│   ├── fetcher.py       # 网页获取（集成 Scrapling）
│   ├── parser.py        # HTML 解析
│   ├── converter.py     # Markdown 转换
│   └── utils.py         # 工具函数
└── references/
    └── api.md           # API 参考文档
```

### 核心流程

```
用户提供 URL
    ↓
验证 URL 格式
    ↓
判断是否使用隐身模式
    ↓
使用 Scrapling 获取页面
    ├── 基础模式: Fetcher
    └── 隐身模式: StealthyFetcher
    ↓
解析 DOM (BeautifulSoup)
    ↓
移除无关内容（nav, header, footer, ads）
    ↓
转换为 Markdown（自定义转换器）
    ↓
添加元数据头部
    ↓
输出 .md 文件
```

### Scrapling StealthyFetcher 特性

| 特性 | 说明 |
|------|------|
| TLS 指纹模拟 | 模拟 Chrome/Firefox 等浏览器指纹 |
| 隐身检测规避 | 隐藏自动化特征 |
| Cloudflare 绕过 | 自动处理 Turnstile/Interstitial |
| 网络策略 | 支持 network_idle、dom_content_loaded 等 |
| 代理支持 | HTTP/SOCKS 代理，代理轮换 |
| 广告屏蔽 | 内置 ~3500 广告/追踪域名黑名单 |
| DNS 防泄漏 | 支持 Cloudflare DoH |

## 验收标准

1. ✅ 能成功转换包含标题、段落、列表的简单网页
2. ✅ 能正确提取并标记代码块语言类型
3. ✅ 表格能正确转换为 Markdown 表格格式
4. ✅ 图片链接能正确转换为 `![alt](url)` 格式
5. ✅ 生成的 Markdown 文件语法正确，可被主流 Markdown 编辑器渲染
6. ✅ 命令行参数正常工作
7. ✅ stealthy-fetch 能绕过 Cloudflare 保护
8. ✅ 错误信息清晰友好

## 后续扩展

- [ ] 支持图片下载到本地
- [ ] 支持 RSS/Atom 订阅源
- [ ] 配置文件支持 (.web2md.yaml)
- [ ] 交互式预览