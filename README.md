# Web2Markdown

将网页 URL 转换为干净的 Markdown 格式。这是一个 Claude Code Skill，可直接通过对话使用。

## 使用方法

### 基本用法

直接告诉 Claude："获取 https://github.com/icantfly/web2markdown-skill 并转换为 Markdown"

### 使用隐身模式（绕过反爬）

对于有反爬机制的网站（如 Cloudflare 保护），使用隐身模式：

```
fetch https://github.com/icantfly/web2markdown-skill with stealthy-fetch
```

或更详细地指定选项：

```
使用 scrapling stealthy-fetch 获取 https://github.com/icantfly/web2markdown-skill，启用网络等待和 AI 优化模式
```

### 命令行直接运行

```bash
python scripts/web2md.py "https://example.com"
```

## 功能特性

- 🌐 支持任意网页 URL 转换为 Markdown
- 📝 保留标题、段落、列表、引用等格式
- 💻 识别并标记代码块语言（Python, JavaScript 等）
- 📊 转换表格为 Markdown 表格格式
- 🖼️ 图片自动转换为 `![alt](url)` 格式
- 🔗 链接保留并转换为 Markdown 语法
- 🧹 自动清理广告、导航栏等无关内容
- 📁 支持批量转换（从文件读取 URL 列表）
- ⏱️ 请求超时和重试机制
- 🕵️ **隐身模式** - 绕过 Cloudflare、Turnstile 等反爬机制

## stealthy-fetch 详解

本项目使用 [Scrapling](https://github.com/D4Vinci/Scrapling) 的 `stealthy-fetch` 命令提供强大的反爬绕过能力：

### 常用选项

| 选项 | 说明 |
|------|------|
| `--timeout` | 超时时间（毫秒），默认 30000 |
| `--network-idle` | 等待网络空闲后再抓取 |
| `--solve-cloudflare` | 自动解决 Cloudflare 挑战 |
| `--headless` / `--no-headless` | 是否无头模式运行 |
| `--css-selector` | 使用 CSS 选择器提取特定内容 |
| `--ai-targeted` | AI 优化模式，优化内容提取 |
| `--wait` | 页面加载后额外等待时间（毫秒） |
| `--block-ads` | 屏蔽广告和追踪域名 |
| `--allow-webgl` / `--block-webgl` | WebGL 设置 |
| `--hide-canvas` | 为 Canvas 操作添加噪声 |
| `--proxy` | 代理地址 |

### 使用示例

**基本隐身抓取：**
```bash
scrapling extract stealthy-fetch "https://github.com/icantfly/web2markdown-skill" output.md
```

**解决 Cloudflare 挑战：**
```bash
scrapling extract stealthy-fetch "https://cloudflare-protected.com" page.html --solve-cloudflare
```

**提取特定内容（仓库文件列表）：**
```bash
scrapling extract stealthy-fetch "https://github.com/user/repo/tree/main" files.md --css-selector "tr[data-target='virtualized-list.rowContent']"
```

**AI 优化模式（适合 AI 消费）：**
```bash
scrapling extract stealthy-fetch "https://docs.example.com" doc.md --ai-targeted --network-idle
```

**完整示例（获取 GitHub 仓库并提取代码）：**
```bash
scrapling extract stealthy-fetch "https://github.com/D4Vinci/Scrapling" repo.md \
    --timeout 60000 \
    --network-idle \
    --ai-targeted \
    --block-ads
```

### StealthyFetcher 技术特性

- 🛡️ **指纹伪造** - 模拟真实浏览器的 TLS 指纹和 HTTP/2 行为
- 🤖 **自动绕过** - 自动处理 Cloudflare Turnstile/Interstitial 挑战
- 🎭 **隐身检测** - 隐藏自动化特征，模拟真实用户
- ⏳ **网络等待** - 支持等待网络空闲、DOM 就绪等多种策略
- 🌐 **代理支持** - 支持 HTTP/SOCKS 代理，可配置代理轮换
- 🚫 **广告屏蔽** - 内置 ~3500 个广告/追踪域名黑名单
- 📍 **DNS 防泄漏** - 可通过 Cloudflare DoH 路由 DNS 查询

## 项目结构

```
web2markdown-skill/
├── SPEC.md              # 项目规范文档
├── README.md            # 本文档
├── SKILL.md             # Claude Skill 定义
├── requirements.txt     # Python 依赖
├── scripts/
│   ├── web2md.py        # 入口脚本
│   ├── fetch_page.py    # 网页获取脚本
│   └── convert_to_md.py # HTML转Markdown脚本
├── src/
│   ├── __init__.py
│   ├── main.py          # CLI 入口
│   ├── fetcher.py       # 网页获取模块（集成 Scrapling）
│   ├── parser.py        # HTML 解析模块
│   ├── converter.py     # Markdown 转换模块
│   └── utils.py         # 工具函数
└── references/
    └── api.md           # API 参考文档
```

## 安装依赖

```bash
# 安装基础依赖
pip install requests beautifulsoup4 lxml

# 安装 scrapling（可选，用于隐身模式）
pip install "scrapling[shell]"
scrapling install  # 安装浏览器驱动
```

## 后续计划

- [ ] 支持图片下载到本地
- [ ] 支持 RSS/Atom 订阅源
- [ ] 配置文件支持
- [ ] 交互式预览

## 许可证

MIT License