---
name: web2markdown
description: Convert webpage URL to clean Markdown format. Use when user provides a URL and wants the content converted to Markdown for documentation, notes, or archiving. Supports stealth mode to bypass anti-bot systems like Cloudflare.
---

# Web to Markdown Skill

将网页 URL 转换为干净的 Markdown 格式。这个 Skill 可以直接通过对话使用，无需运行额外的命令。

## When to Use

当用户满足以下任一条件时使用此 Skill：

- 用户提供了一个网页 URL，要求转换为 Markdown
- 用户想将网页内容保存为本地 Markdown 文件
- 用户需要提取文档页面、博客文章等内容
- 用户需要抓取受 Cloudflare 等反爬保护的目标网站

## 使用方式

### 方式一：直接对话（推荐）

用户只需要提供 URL，Claude 会自动处理：

```
用户：获取 https://example.com 的内容并转为 Markdown
```

### 方式二：隐身模式（用于反爬网站）

对于有反爬机制的网站，明确使用 stealthy-fetch：

```
用户：用 stealthy-fetch 获取 https://github.com/user/repo
用户：fetch https://cloudflare-protected.com with stealthy-fetch
用户：使用 scrapling 的 stealthy-fetch 命令获取这个页面
```

### 方式三：命令行脚本

直接运行 Python 脚本：

```bash
# 基础转换
python scripts/web2md.py "https://example.com"

# 使用 scrapling CLI（需要先安装）
scrapling extract stealthy-fetch "https://example.com" output.md
```

## 抓取选项说明

### stealthy-fetch 命令选项

| 选项 | 说明 | 示例 |
|------|------|------|
| `--timeout` | 超时时间（毫秒） | `--timeout 60000` |
| `--network-idle` | 等待网络空闲 | 适用于动态加载页面 |
| `--solve-cloudflare` | 自动解决 Cloudflare 挑战 | 用于 Cloudflare 保护的站点 |
| `--ai-targeted` | AI 优化模式 | 优化 AI 消费场景 |
| `--css-selector` | CSS 选择器 | `--css-selector ".content"` |
| `--block-ads` | 屏蔽广告 | 减少无关内容 |
| `--proxy` | 代理 | `--proxy "http://host:port"` |

### stealthy-fetch 使用示例

```bash
# 基本隐身抓取
scrapling extract stealthy-fetch "https://example.com" output.md

# 解决 Cloudflare 挑战
scrapling extract stealthy-fetch "https://cloudflare-protected.com" page.html --solve-cloudflare

# AI 优化模式
scrapling extract stealthy-fetch "https://docs.example.com" doc.md --ai-targeted --network-idle

# 带超时和网络等待
scrapling extract stealthy-fetch "https://github.com/user/repo" repo.md --timeout 60000 --network-idle

# 提取特定内容
scrapling extract stealthy-fetch "https://example.com" main.md --css-selector "article.main-content"
```

## 转换规则

### 保留的内容

- 页面标题和主要标题（h1-h6）
- 段落文本
- 有序和无序列表
- 代码块（保留语言标记）
- 表格
- 图片（转为 `![alt](url)` 格式）
- 链接（转为 `[text](url)` 格式）
- 引用块

### 移除的内容

- 导航菜单
- 广告
- 社交分享按钮
- 侧边栏
- 评论区
- 页脚
- Cookie 通知
- 弹窗/模态框

## 输出格式

转换完成后返回 Markdown 内容，包含元数据头部：

```markdown
# 页面标题

> Source: https://example.com/article

页面描述（如果有）...

## 章节标题

内容段落...

```python
def example():
    print("代码块")
```

| 列1 | 列2 |
|-----|-----|
| 值1 | 值2 |
```

## 依赖安装

如果缺少依赖，提示用户安装：

```bash
pip install requests beautifulsoup4 lxml
pip install "scrapling[shell]"  # 可选，用于隐身模式
```

## 错误处理

- **无效 URL**：返回错误并建议检查 URL 格式
- **网络超时**：建议重试或检查网络连接
- **解析错误**：返回原始错误信息
- **空内容**：提示页面无可提取内容

## 技术说明

本项目底层使用 [Scrapling](https://github.com/D4Vinci/Scrapling) 框架：

- **StealthyFetcher** - 提供隐身抓取能力，绕过反爬检测
- **DynamicFetcher** - 支持 JavaScript 渲染的页面
- **自适应解析** - 自动跟踪页面结构变化