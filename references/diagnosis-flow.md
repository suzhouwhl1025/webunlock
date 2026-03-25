# 诊断流程规范

本文档定义 AI 如何诊断网页访问问题并与用户交互。

## 诊断触发条件

当用户请求访问一个网页时，AI 应该：

1. 首先尝试用 `webunlock.py --diagnose URL` 诊断
2. 如果返回 `status: "error"`，说明有访问障碍
3. 如果返回 `status: "ok"`，直接返回内容

## 诊断结果解读

### 成功结果

```json
{
  "status": "ok",
  "url": "https://example.com",
  "message": "网页可以正常访问",
  "method": "curl"
}
```

### 失败结果

```json
{
  "status": "error",
  "error_type": "cloudflare",
  "type": "cloudflare",
  "description": "目标网站使用了 Cloudflare CDN 防爬保护",
  "recommendations": [
    {
      "name": "cloudscraper",
      "priority": 1,
      "reason": "轻量级，自动化处理 Cloudflare 挑战，无需安装浏览器"
    }
  ],
  "severity": "high",
  "tools_available": false,
  "user_consent_required": true
}
```

## AI 交互流程

### Step 1: 诊断问题

执行：`python3 {baseDir}/scripts/webunlock.py --diagnose <URL>`

### Step 2: 向用户解释问题

根据 `error_type` 和 `description` 向用户解释：

| error_type | 说明话术 |
|------------|----------|
| cloudflare | "目标网站使用了 Cloudflare CDN 防爬保护" |
| generic_captcha | "页面包含验证码挑战" |
| js_redirect | "页面使用 JavaScript 进行重定向" |
| js_obfuscation | "页面内容被 JavaScript 混淆加密" |
| akamai | "网站使用了 Akamai Bot Manager 防护" |
| perimeterx | "网站使用了 PerimeterX 防护" |
| forbidden_403 | "服务器拒绝访问 (HTTP 403)" |
| unauthorized_401 | "需要认证才能访问 (HTTP 401)" |
| anti_bot | "网站使用了反爬/机器人检测" |
| timeout | "连接超时" |
| connection_refused | "连接被服务器拒绝" |

### Step 3: 推荐解决方案

根据 `recommendations` 列出工具选项：

**格式**：
```
推荐方案：
**ToolName**（优先级）- 原因
```

**示例**：
```
推荐方案：
1. **cloudscraper**（推荐）- 轻量级，自动化处理 Cloudflare 挑战，无需安装浏览器
2. **Playwright** - 完整浏览器模拟，适合复杂挑战
```

### Step 4: 询问用户同意

**必须明确询问**：
```
需要我帮你安装吗？（是/否）
```

### Step 5: 用户同意后安装

执行：`python3 {baseDir}/scripts/installer.py --install <TOOL_NAME>`

**安装过程中**：
- 告知用户等待
- cloudscraper 安装较快（约几秒）
- Playwright 需要安装浏览器（可能需要几分钟）

### Step 6: 安装后重试

执行：`python3 {baseDir}/scripts/webunlock.py --access <URL>`

- 如果返回 `status: "ok"`，返回内容
- 如果仍然失败，返回新的诊断结果

### Step 7: 循环诊断

如果重试后仍有问题：
1. 再次向用户解释新问题
2. 推荐其他工具（如有）
3. 询问是否继续
4. 最多循环 3 次

### Step 8: GitHub 搜索（终极方案）

如果以上所有方法都无法解决问题：
1. 告知用户当前问题较为特殊
2. 在 GitHub 上搜索相关的爬虫/反爬项目
3. 搜索关键词：`site:github.com <网站域名> scraper` 或 `site:github.com anti-captcha <网站名>`
4. 向用户推荐找到的项目
5. 提供安装和使用说明

**GitHub 搜索示例**：
```
site:github.com cloudscraper bypass
site:github.com anti-captcha 12306
site:github.com scraper <网站域名>
```

### Step 9: 油猴脚本方案

对于某些特定网站，油猴脚本可能是最佳解决方案：
1. 说明油猴脚本可以直接在浏览器中运行，难以被检测
2. 询问用户是否愿意安装油猴脚本
3. 提供 Tampermonkey 安装链接
4. 在 Greasy Fork 上搜索相关脚本

## 用户不同意时

如果用户选择"否"或表示不想安装：
- 感谢用户
- 说明后续可以随时再试
- 提供手动解决建议（如果适用）

## 错误处理

### 工具安装失败

```json
{
  "status": "error",
  "tool": "playwright",
  "message": "Failed to install playwright",
  "error_output": "..."
}
```

AI 应该：
1. 告知用户安装失败
2. 显示错误信息
3. 建议手动安装或尝试其他工具

## 响应示例

### 示例 1：Cloudflare 保护

**用户**：`访问 https://example-cf.com`

**AI**：
```
好的，让我先诊断一下这个问题～
```

```bash
python3 {baseDir}/scripts/webunlock.py --diagnose https://example-cf.com
```

**AI**：
```
检测到：Cloudflare CDN 防爬保护 🔒

原因：目标网站使用了 Cloudflare 的防护服务，标准请求会被拦截。

推荐方案：
1. **cloudscraper**（推荐）- 轻量级，无需安装浏览器
2. **Playwright** - 完整浏览器模拟，适合复杂挑战

需要我帮你安装吗？（是/否）
```

### 示例 2：验证码

**用户**：`帮我看看这个页面 https://example-captcha.com`

**AI**：
```
好的，让我诊断一下～
```

```bash
python3 {baseDir}/scripts/webunlock.py --diagnose https://example-captcha.com
```

**AI**：
```
检测到：验证码挑战 🤖

原因：网站需要通过人机验证，自动化工具无法直接通过。

推荐方案：
1. **ddddocr**（推荐）- 国产 OCR 验证码识别，完全本地运行，无需 API Key
2. **Playwright** - 完整浏览器环境

需要我帮你安装吗？（是/否）
```

### 示例 3：成功访问

**用户**：`访问 https://example.com`

**AI**：
```
好的，让我试试～
```

```bash
python3 {baseDir}/scripts/webunlock.py --access https://example.com
```

**AI**：
```
搞定啦～ 页面可以正常访问 ✓

[返回页面内容]
```
