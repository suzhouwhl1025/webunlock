# WebUnlock

诊断并解决网页访问障碍：反爬检测、验证码、JavaScript 挑战、加密内容。

## 功能特点

- **智能诊断**：自动识别网页访问失败的原因
- **按需安装**：只在需要时安装所需的工具
- **无需 API Key**：所有工具完全本地运行
- **跨平台**：支持 Windows、macOS、Linux

## 支持的问题类型

| 问题类型 | 描述 |
|----------|------|
| Cloudflare | Cloudflare CDN 防爬保护 |
| 验证码 | 各类图形验证码、算术验证码 |
| JavaScript 重定向 | 页面使用 JS 进行重定向 |
| JS 混淆/加密 | 页面内容被 JavaScript 混淆加密 |
| Akamai | Akamai Bot Manager 防护 |
| PerimeterX | PerimeterX 防护 |
| HTTP 403/401 | 服务器拒绝访问 |

## 内置工具

| 工具 | 用途 |
|------|------|
| cloudscraper | 轻量级 Cloudflare 绕过 |
| Playwright | 完整浏览器自动化 |
| py_mini_racer | JavaScript 执行引擎 |
| ddddocr | 本地 OCR 验证码识别 |

## 安装

```bash
# 克隆仓库
git clone https://github.com/suzhouwhl1025/webunlock.git

# 进入目录
cd webunlock
```

## 使用方法

### 1. 诊断网页问题

```bash
python3 scripts/webunlock.py --diagnose https://example.com
```

### 2. 访问网页（完整流程）

```bash
python3 scripts/webunlock.py --access https://example.com
```

### 3. 检查已安装工具

```bash
python3 scripts/installer.py --check
```

### 4. 安装指定工具

```bash
python3 scripts/installer.py --install cloudscraper
python3 scripts/installer.py --install playwright
python3 scripts/installer.py --install ddddocr
```

## AI 交互流程

1. AI 尝试访问网页，检测到失败
2. 诊断失败原因（Cloudflare、验证码、JS加密等）
3. 向用户详细说明问题原因
4. 推荐解决方案（需要安装的工具）
5. **询问用户同意后才下载安装**
6. 安装完成后重新访问
7. 如果仍有问题，循环诊断直到解决或推荐 GitHub 方案

## 工作流程

```
用户请求访问网页
       │
       ▼
webunlock.py --diagnose URL
       │
       ▼
  ┌────┴────┐
  │ 成功？  │ ──是──→ 返回内容
  └────┬────┘
       │否
       ▼
  向用户解释问题原因 + 推荐工具
       │
       ▼
  询问用户：是否同意安装？（是/否）
       │
   ┌───┴───┐
   │       │
  是       否
   │       │
   ▼       ▼
安装工具  结束
   │
   ▼
webunlock.py --access URL（使用工具重试）
   │
   ▼
┌──┴──┐
│成功？│
└──┬──┘
 是   否（循环，最多3次）
 │    │
 ▼    ▼
返回  继续诊断或确认无法解决
```

## 油猴脚本方案

对于某些特定网站，油猴脚本可能是最佳解决方案：

1. 安装 [Tampermonkey](https://www.tampermonkey.net/) 扩展
2. 在 [Greasy Fork](https://greasyfork.org/) 搜索相关脚本
3. 脚本直接在浏览器中运行，难以被检测

## GitHub 搜索（终极方案）

当所有工具都无法解决问题时，在 GitHub 上搜索相关项目：

```
site:github.com <网站域名> scraper
site:github.com anti-captcha <网站名>
```

## OpenClaw 集成

将此 skill 集成到 OpenClaw：

1. 将仓库内容放到 OpenClaw 的 skills 目录
2. 按照 OpenClaw 的 skill 格式配置
3. AI 将自动使用此 skill 解决网页访问问题

## License

Apache-2.0
