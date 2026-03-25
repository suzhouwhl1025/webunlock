# 工具指南

本文档详细介绍各个工具的用途、安装方式、适用场景和限制。

## 工具概览

| 工具 | 安装大小 | 安装时间 | 需要 API Key | 适用场景 |
|------|----------|----------|--------------|----------|
| cloudscraper | ~1 MB | 几秒 | 否 | Cloudflare 简单挑战 |
| Playwright | ~300 MB+ | 几分钟 | 否 | 复杂反爬、JS 重定向 |
| py_mini_racer | ~50 MB | 1-2 分钟 | 否 | JS 反混淆 |
| ddddocr | ~100 MB | 1-2 分钟 | 否 | 验证码识别 |

---

## cloudscraper

### 简介

cloudscraper 是一个轻量级的 Python 库，专门用于绕过 Cloudflare 等反爬虫防护。它模拟浏览器的 JavaScript 挑战过程，无需安装浏览器。

### 安装

```bash
pip install cloudscraper
```

### 适用场景

- ✅ Cloudflare 简单 JavaScript 挑战
- ✅ 基础的 Cloudflare cookie 验证
- ✅ 访问受 Cloudflare 保护的普通网站

### 不适用场景

- ❌ 复杂的 Cloudflare 挑战（如 Turnstile）
- ❌ 需要执行复杂 JavaScript 的网站
- ❌ 需要渲染动态内容的网站
- ❌ 有验证码的页面

### 使用方式

安装后，Python 代码可以直接使用：

```python
import cloudscraper

scraper = cloudscraper.create_scraper()
response = scraper.get("https://example.com")
print(response.text)
```

### 限制

- 对于某些网站的复杂挑战可能失败
- 无法处理需要真实浏览器环境的防护
- 不支持验证码自动识别

---

## Playwright

### 简介

Playwright 是一个现代化的浏览器自动化库，支持 Chromium、Firefox 和 WebKit。它可以完全控制浏览器，执行 JavaScript，模拟真实用户行为。

### 安装

```bash
# 安装 Playwright
pip install playwright

# 安装 Chromium 浏览器（约 150-300 MB）
python -m playwright install chromium
```

### 适用场景

- ✅ 复杂反爬虫防护（Cloudflare、Akamai、PerimeterX 等）
- ✅ JavaScript 重定向
- ✅ 动态内容渲染
- ✅ 需要模拟用户交互的网站
- ✅ 验证码 UI（但不能自动识别）

### 不适用场景

- ❌ 需要登录的网站（除非提供凭证）
- ❌ 极度对抗性的网站（可能仍会检测到自动化）

### 使用方式

安装后，Python 代码可以直接使用：

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://example.com")
    content = page.content()
    browser.close()
```

### 限制

- 安装包较大，需要下载浏览器
- 首次安装较慢
- 在某些极度对抗性的网站上可能被检测

---

## ddddocr

### 简介

ddddocr 是目前最流行的开源 OCR 验证码识别工具，由 YOLO 算法驱动，专门针对中文验证码优化。支持多种验证码类型：普通字符验证码、算术验证码、滑动验证码等。完全本地运行，无需 API Key。

### 安装

```bash
pip install ddddocr
```

### 适用场景

- ✅ 普通图形验证码（数字、字母、汉字）
- ✅ 算术验证码（如 "3+5="）
- ✅ 滑动验证码（部分）
- ✅ 中文验证码

### 不适用场景

- ❌ 需要交互的验证码（如点选验证码）
- ❌ 复杂场景验证码（如 12306）
- ❌ 带干扰线的复杂验证码（效果可能不佳）

### 使用方式

```python
import ddddocr

ocr = ddddocr.DdddOcr(show_ad=False)
with open('captcha.jpg', 'rb') as f:
    result = ocr.classification(f.read())
print(result)  # 输出识别结果
```

### 限制

- 对某些特殊字体或加干扰线的验证码识别率可能不高
- 滑动验证码需要配合其他工具使用

---

## Tampermonkey（油猴脚本）

### 简介

油猴（Tampermonkey）是一款浏览器扩展，允许用户运行 JavaScript 脚本来修改网页行为。对于某些反爬问题，油猴脚本可以在浏览器端直接处理，避免了服务器端的检测。

### 安装

1. 在浏览器中安装 Tampermonkey 扩展：
   - [Chrome Web Store](https://chrome.google.com/webstore/detail/tampermonkey/dhdgffkkebhmkfjojejmpbldmpobfkfo)
   - [Firefox Add-ons](https://addons.mozilla.org/en-US/firefox/addon/tampermonkey/)
   - [Microsoft Edge](https://microsoftedge.microsoft.com/addons/detail/tampermonkey/iikmkjmpaadaobahmlepeloendndfphd)

2. 安装后，在 [Greasy Fork](https://greasyfork.org/) 或 [OpenUserJS](https://openuserjs.org/) 搜索相关脚本

### 适用场景

- ✅ 绕过简单的反爬检测
- ✅ 自动填写验证码
- ✅ 清除 cookie/指纹追踪
- ✅ 模拟用户行为（滚动、点击）
- ✅ 修改请求头

### 不适用场景

- ❌ 需要服务器端处理的复杂验证码
- ❌ 需要专业工具的强加密

### 推荐脚本

| 脚本名称 | 功能 | 安装地址 |
|----------|------|----------|
| 解除网页限制 | 禁用右键、复制等限制 | Greasy Fork |
| 广告拦截 | 去除广告和追踪 | AdGuard |
| 自动填写验证码 | 配合 ddddocr 使用 | 自定义 |

### 使用方式

1. 安装 Tampermonkey 扩展
2. 创建新脚本或从 Greasy Fork 安装现成脚本
3. 脚本会在匹配的网页上自动运行

---

## py_mini_racer

### 简介

py_mini_racer 是 Google V8 JavaScript 引擎的 Python 绑定，可以在 Python 中执行 JavaScript 代码。

### 安装

```bash
pip install py_mini_racer
```

### 适用场景

- ✅ JavaScript 反混淆
- ✅ 解析加密的 JavaScript 代码
- ✅ 执行简单的 JS 重定向逻辑
- ✅ 辅助分析恶意 JavaScript

### 不适用场景

- ❌ 需要 DOM 环境的网页
- ❌ 需要渲染页面的网站
- ❌ 依赖外部资源的 JavaScript

### 使用方式

```python
from py_mini_racer import MiniRacer

ctx = MiniRacer()
ctx.eval("""
    function decode(str) {
        return atob(str);
    }
    decode('SGVsbG8gV29ybGQ=');
""")
```

### 限制

- 不包含 DOM 环境
- 无法访问 window/document 对象
- 某些复杂的 Node.js 代码可能不兼容

---

## 平台差异

### Windows

**Python 包安装**：`pip install xxx`

**Playwright 浏览器安装**：
```cmd
python -m playwright install chromium
```

**常见问题**：
- 权限不足：使用管理员运行
- 找不到 Python：在 PATH 中添加 Python 目录

### macOS

**Python 包安装**：`pip3 install xxx`（可能需要 `--user`）

**苹果芯片 (M1/M2/M3)**：
- py_mini_racer 可能需要 Rosetta 2
- Playwright 支持原生 ARM64

**常见问题**：
- 系统保护阻止安装：允许"任何来源"应用（在系统偏好设置中）

### Linux

**Python 包安装**：`pip3 install xxx`

**Playwright 依赖**（Ubuntu/Debian）：
```bash
sudo apt install libglib2.0-0 libnss3 libnspr4 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2
```

**Playwright 浏览器安装**：
```bash
python3 -m playwright install chromium
```

**常见问题**：
- 缺少依赖：安装 Playwright 时会提示需要哪些依赖

---

## 选择指南

### 我应该用哪个工具？

| 场景 | 推荐工具 | 原因 |
|------|----------|------|
| 简单 Cloudflare 保护 | cloudscraper | 轻量、快速 |
| 复杂反爬/JS 重定向 | Playwright | 完整浏览器环境 |
| JS 反混淆/加密 | py_mini_racer | V8 引擎执行 JS |
| 验证码识别 | ddddocr | 本地 OCR，无需 API Key |
| 浏览器端处理 | 油猴脚本 | 直接在浏览器运行，难以被检测 |

### 工具组合

**最强组合**（覆盖大多数场景）：
- Playwright + ddddocr
- 可以处理几乎所有常见的网页防护

**浏览器优先组合**：
- 油猴脚本 + 手动处理
- 在真实浏览器环境中运行，最难被检测

**轻量组合**：
- cloudscraper
- 用于简单的 Cloudflare 保护

**开发/研究组合**：
- py_mini_racer + cloudscraper
- 用于分析 JS 代码和绕过简单防护
