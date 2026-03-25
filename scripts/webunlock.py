#!/usr/bin/env python3
"""
WebUnlock - Diagnose and resolve web access barriers.

Uses only Python stdlib and curl. No external dependencies required.

Modes:
  --diagnose URL          Diagnose why access failed
  --access URL            Full flow: diagnose -> recommend -> output
  --check-tools           Check which tools are available
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import urllib.request
import urllib.error
from pathlib import Path
from typing import Optional

SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPT_DIR.parent / "data"
DETECTION_RULES_PATH = DATA_DIR / "detection_rules.json"

DEFAULT_TIMEOUT = 15


# ---------------------------------------------------------------------------
# Detection rules loader
# ---------------------------------------------------------------------------

def load_detection_rules() -> dict:
    """Load detection rules from JSON file."""
    if not DETECTION_RULES_PATH.exists():
        return {"rules": []}
    with open(DETECTION_RULES_PATH, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# URL fetching
# ---------------------------------------------------------------------------

def fetch_url(url: str, timeout: int = DEFAULT_TIMEOUT) -> tuple[Optional[str], int, Optional[str]]:
    """Fetch URL with curl. Returns (content, status_code, error)."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
        output_path = f.name

    try:
        cmd = [
            "curl", "-s", "-S", "-L",
            "--max-time", str(timeout),
            "-o", output_path,
            "-w", "%{http_code}",
            "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            url
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 10)

        status_code_str = result.stdout.strip()
        status_code = int(status_code_str) if status_code_str.isdigit() else 0

        try:
            content = Path(output_path).read_text(encoding="utf-8", errors="ignore")
        except Exception:
            content = ""

        if result.returncode != 0 and not status_code:
            error_msg = result.stderr.strip() if result.stderr else "Unknown error"
            if "timeout" in error_msg.lower():
                return None, 0, "timeout"
            if "refused" in error_msg.lower():
                return None, 0, "connection_refused"
            return None, 0, error_msg

        return content, status_code, None
    except subprocess.TimeoutExpired:
        return None, 0, "timeout"
    except Exception as e:
        return None, 0, str(e)
    finally:
        try:
            Path(output_path).unlink()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Diagnosis logic
# ---------------------------------------------------------------------------

def diagnose_failure(content: str, status_code: int, error: Optional[str], rules: list) -> dict:
    """Diagnose the type of access failure based on content and rules."""
    content_lower = content.lower()

    for rule in rules:
        rule_id = rule.get("id", "")
        patterns = rule.get("patterns", [])
        status_codes = rule.get("status_codes", [])
        rule_error = rule.get("error", "")

        # Check error type
        if rule_error and error:
            if rule_error in error.lower():
                return build_diagnosis_result(rule)

        # Check status code
        if status_codes and status_code in status_codes:
            # For anti_bot patterns, also check content
            if rule_id == "anti_bot":
                matched = any(p.lower() in content_lower for p in patterns)
                if matched:
                    return build_diagnosis_result(rule)
                continue
            return build_diagnosis_result(rule)

        # Check content patterns
        if patterns:
            matched = any(p.lower() in content_lower for p in patterns)
            if matched:
                # Check condition if present
                condition = rule.get("condition", "")
                if condition:
                    if "content_length <" in condition:
                        threshold = int(condition.split("<")[1].strip())
                        if len(content) >= threshold:
                            continue
                return build_diagnosis_result(rule)

    # Default: unknown
    if error == "timeout":
        return build_diagnosis_result({"id": "timeout", "type": "timeout", "description": "连接超时", "tools": []})
    if error == "connection_refused":
        return build_diagnosis_result({"id": "connection_refused", "type": "connection_refused", "description": "连接被拒绝，可能是 IP 被封禁", "tools": []})
    if status_code == 403:
        return build_diagnosis_result({"id": "forbidden_403", "type": "http_error", "description": "服务器拒绝访问 (HTTP 403)", "tools": []})
    if status_code == 401:
        return build_diagnosis_result({"id": "unauthorized_401", "type": "http_error", "description": "需要认证才能访问 (HTTP 401)", "tools": []})

    return {
        "error_type": "unknown",
        "description": "未知原因导致的访问失败",
        "recommendations": [],
        "tools_available": False
    }


def build_diagnosis_result(rule: dict) -> dict:
    """Build diagnosis result from a matched rule."""
    return {
        "error_type": rule.get("id", "unknown"),
        "type": rule.get("type", "unknown"),
        "description": rule.get("description", "访问被阻止"),
        "recommendations": rule.get("tools", []),
        "severity": rule.get("severity", "medium"),
        "tools_available": False
    }


# ---------------------------------------------------------------------------
# Tool availability check
# ---------------------------------------------------------------------------

def check_tool_installed(tool_name: str) -> bool:
    """Check if a tool is already installed."""
    check_map = {
        "cloudscraper": "cloudscraper",
        "playwright": "playwright",
        "py_mini_racer": "mini_racer",
        "ddddocr": "ddddocr",
    }

    module_name = check_map.get(tool_name)
    if not module_name:
        return False

    try:
        result = subprocess.run(
            [sys.executable, "-c", f"import {module_name}; print('ok')"],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.returncode == 0 and "ok" in result.stdout
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def cmd_diagnose(url: str):
    """Diagnose why access to URL failed."""
    rules_data = load_detection_rules()
    rules = rules_data.get("rules", [])

    content, status_code, error = fetch_url(url)

    # First check: if we got content with 200 and no anti-bot markers, it's likely OK
    if content and status_code == 200 and not error:
        for rule in rules:
            patterns = rule.get("patterns", [])
            if patterns and any(p.lower() in content.lower() for p in patterns):
                result = diagnose_failure(content, status_code, error, rules)
                result["url"] = url
                result["status_code"] = status_code
                result["user_consent_required"] = True
                print(json.dumps(result, ensure_ascii=False, indent=2))
                return

        # No issues found, return success
        print(json.dumps({
            "status": "ok",
            "url": url,
            "status_code": 200,
            "message": "网页可以正常访问",
            "method": "curl"
        }, ensure_ascii=False, indent=2))
        return

    # Diagnose the failure
    result = diagnose_failure(content or "", status_code, error, rules)
    result["url"] = url
    result["status_code"] = status_code
    result["user_consent_required"] = True

    # Check if any recommended tools are available
    available_tools = []
    for rec in result.get("recommendations", []):
        tool_name = rec.get("name", "")
        if check_tool_installed(tool_name):
            available_tools.append(tool_name)
    result["tools_available"] = len(available_tools) > 0
    result["available_tools"] = available_tools

    print(json.dumps(result, ensure_ascii=False, indent=2))


def cmd_check_tools():
    """Check which tools are available."""
    tools = ["cloudscraper", "playwright", "py_mini_racer", "ddddocr"]
    available = {}

    for tool in tools:
        available[tool] = check_tool_installed(tool)

    print(json.dumps({
        "status": "ok",
        "tools": available
    }, ensure_ascii=False, indent=2))


def cmd_access(url: str):
    """Full access flow: diagnose and output content if possible."""
    rules_data = load_detection_rules()
    rules = rules_data.get("rules", [])

    content, status_code, error = fetch_url(url)

    # Check if access is successful
    if content and status_code == 200 and not error:
        # Verify no anti-bot markers
        content_lower = content.lower()
        blocked = False
        for rule in rules:
            patterns = rule.get("patterns", [])
            if patterns and any(p.lower() in content_lower for p in patterns):
                blocked = True
                break

        if not blocked:
            print(json.dumps({
                "status": "ok",
                "url": url,
                "content": content[:10000],
                "content_type": "html",
                "status_code": 200,
                "method": "curl"
            }, ensure_ascii=False, indent=2))
            return

    # Access blocked, return diagnosis
    result = diagnose_failure(content or "", status_code, error, rules)
    result["url"] = url
    result["status_code"] = status_code
    result["user_consent_required"] = True

    # Check available tools
    available_tools = []
    for rec in result.get("recommendations", []):
        tool_name = rec.get("name", "")
        if check_tool_installed(tool_name):
            available_tools.append(tool_name)
    result["tools_available"] = len(available_tools) > 0
    result["available_tools"] = available_tools

    print(json.dumps(result, ensure_ascii=False, indent=2))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="WebUnlock - Diagnose and resolve web access barriers",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Modes:
  webunlock.py --diagnose URL    Diagnose why access failed
  webunlock.py --access URL       Full access flow with diagnosis
  webunlock.py --check-tools     Check installed tools

Examples:
  python3 webunlock.py --diagnose https://example.com
  python3 webunlock.py --check-tools
  python3 webunlock.py --access https://example.com
"""
    )

    parser.add_argument("--diagnose", metavar="URL", help="Diagnose access problem")
    parser.add_argument("--access", metavar="URL", help="Full access flow")
    parser.add_argument("--check-tools", action="store_true", help="Check available tools")

    args = parser.parse_args()

    if args.check_tools:
        cmd_check_tools()
    elif args.diagnose:
        cmd_diagnose(args.diagnose)
    elif args.access:
        cmd_access(args.access)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
