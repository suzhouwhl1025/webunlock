#!/usr/bin/env python3
"""
WebUnlock Tool Installer - Installs required tools on demand.

Uses only Python stdlib and pip. No external dependencies required.

Modes:
  --install TOOL       Install a specific tool
  --check              Check which tools are installed
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent

TOOLS = {
    "cloudscraper": {
        "package": "cloudscraper",
        "description": "Lightweight Cloudflare bypass",
        "requires_browser": False,
        "requires_api_key": False,
    },
    "playwright": {
        "package": "playwright",
        "description": "Full browser automation",
        "requires_browser": True,
        "browser": "chromium",
        "requires_api_key": False,
    },
    "py_mini_racer": {
        "package": "py_mini_racer",
        "description": "JavaScript execution engine",
        "requires_browser": False,
        "requires_api_key": False,
    },
    "ddddocr": {
        "package": "ddddocr",
        "description": "OCR-based CAPTCHA recognition (Chinese)",
        "requires_browser": False,
        "requires_api_key": False,
    },
}


def get_platform() -> str:
    """Get current platform."""
    system = platform.system().lower()
    if system == "windows":
        return "windows"
    elif system == "darwin":
        return "macos"
    elif system == "linux":
        return "linux"
    return "unknown"


def check_python_package(package: str) -> bool:
    """Check if a Python package is installed."""
    module_map = {
        "cloudscraper": "cloudscraper",
        "playwright": "playwright",
        "py_mini_racer": "mini_racer",
    }
    module_name = module_map.get(package, package.replace("-", "_"))

    try:
        result = subprocess.run(
            [sys.executable, "-c", f"import {module_name}; print('ok')"],
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.returncode == 0 and "ok" in result.stdout
    except Exception:
        return False


def install_python_package(package: str) -> tuple[bool, str]:
    """Install a Python package via pip."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", package],
            capture_output=True,
            text=True,
            timeout=300
        )
        success = result.returncode == 0
        output = result.stderr if not success else result.stdout
        return success, output
    except subprocess.TimeoutExpired:
        return False, "Installation timed out"
    except Exception as e:
        return False, str(e)


def install_playwright_browser(browser: str = "chromium") -> tuple[bool, str]:
    """Install Playwright browser."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "playwright", "install", browser],
            capture_output=True,
            text=True,
            timeout=600
        )
        success = result.returncode == 0
        output = result.stderr if not success else result.stdout
        return success, output
    except subprocess.TimeoutExpired:
        return False, "Browser installation timed out"
    except Exception as e:
        return False, str(e)


def cmd_install(tool: str):
    """Install a specific tool."""
    if tool not in TOOLS:
        available = list(TOOLS.keys())
        print(json.dumps({
            "status": "error",
            "error": "UNKNOWN_TOOL",
            "message": f"Unknown tool: {tool}. Available: {available}"
        }, ensure_ascii=False))
        sys.exit(1)

    tool_info = TOOLS[tool]
    package = tool_info["package"]

    # Check if already installed
    if check_python_package(package):
        print(json.dumps({
            "status": "already_installed",
            "tool": tool,
            "package": package,
            "message": f"{tool} is already installed"
        }, ensure_ascii=False))
        return

    # Install main package
    print(json.dumps({
        "status": "installing",
        "tool": tool,
        "package": package,
        "message": f"Installing {package}..."
    }, ensure_ascii=False))

    success, output = install_python_package(package)

    if not success:
        print(json.dumps({
            "status": "error",
            "tool": tool,
            "package": package,
            "message": f"Failed to install {package}",
            "error_output": output[-500:] if len(output) > 500 else output
        }, ensure_ascii=False))
        sys.exit(1)

    # Install browser for playwright
    if tool_info.get("requires_browser"):
        browser = tool_info.get("browser", "chromium")
        print(json.dumps({
            "status": "installing_browser",
            "tool": tool,
            "browser": browser,
            "message": f"Installing {browser} browser (this may take a few minutes)..."
        }, ensure_ascii=False))

        browser_success, browser_output = install_playwright_browser(browser)

        if not browser_success:
            print(json.dumps({
                "status": "warning",
                "tool": tool,
                "step": "browser_install",
                "message": f"Browser installation had issues but {package} is installed",
                "hint": f"Run 'python -m playwright install {browser}' manually if needed",
                "error": browser_output[-500:] if len(browser_output) > 500 else browser_output
            }, ensure_ascii=False))
            return

    # Check for API key requirement
    if tool_info.get("requires_api_key"):
        env_key = tool_info.get("env_key", "")
        api_key = os.environ.get(env_key, "").strip()
        if not api_key or api_key in ("YOUR_API_KEY", "<your_api_key>", ""):
            print(json.dumps({
                "status": "needs_config",
                "tool": tool,
                "message": f"{tool} installed but requires API key",
                "env_var": env_key,
                "setup_url": get_api_key_url(tool)
            }, ensure_ascii=False))
            return

    print(json.dumps({
        "status": "installed",
        "tool": tool,
        "package": package,
        "platform": get_platform()
    }, ensure_ascii=False))


def get_api_key_url(tool: str) -> str:
    """Get API key setup URL for a tool."""
    urls = {
        "2captcha": "https://2captcha.com",
    }
    return urls.get(tool, "")


def cmd_check():
    """Check which tools are installed."""
    tools_status = {}

    for tool, info in TOOLS.items():
        package = info["package"]
        installed = check_python_package(package)
        requires_api_key = info.get("requires_api_key", False)
        env_key = info.get("env_key", "")
        api_key_set = bool(os.environ.get(env_key, "").strip()) if env_key else False

        tools_status[tool] = {
            "installed": installed,
            "package": package,
            "description": info["description"],
            "api_key_required": requires_api_key,
            "api_key_set": api_key_set
        }

    print(json.dumps({
        "status": "ok",
        "platform": get_platform(),
        "tools": tools_status
    }, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description="WebUnlock Tool Installer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Modes:
  --install TOOL       Install a specific tool
  --check              Check installed tools

Tools: cloudscraper, playwright, py_mini_racer, ddddocr

Examples:
  python3 installer.py --install playwright
  python3 installer.py --check
"""
    )

    parser.add_argument("--install", "-i", metavar="TOOL", help="Install a tool")
    parser.add_argument("--check", "-c", action="store_true", help="Check installed tools")

    args = parser.parse_args()

    if args.check:
        cmd_check()
    elif args.install:
        cmd_install(args.install)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
