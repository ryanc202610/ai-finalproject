#!/usr/bin/env python3
"""harness-kit 的 PreToolUse Hook：在 Shell 指令執行前擋下不可逆或高風險的動作。

Claude Code（Bash、PowerShell 工具）與 Codex 共用。從 stdin 讀 Hook 的 JSON，
命中規則時把理由寫到 stderr 並以 exit 2 結束（= 阻擋這次工具呼叫，理由回饋給模型）。

專案可在 .harness/guard.json 調整：
{
  "protected_branches": ["main", "master", "release"],
  "extra_rules": [{"pattern": "terraform\\s+destroy", "reason": "禁止 terraform destroy"}],
  "disabled_rules": ["git-reset-hard"]
}
"""
import json
import os
import re
import sys

DEFAULT_BRANCHES = ["main", "master"]


def build_rules(branches):
    b = "|".join(re.escape(x) for x in branches)
    return [
        ("rm-root",
         r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r)[a-zA-Z]*\s+(/|~|\$HOME)/?(\*|\s|$)",
         "禁止刪除根目錄或家目錄"),
        ("ps-remove-root",
         r"(?i)\b(Remove-Item|ri|rm|rmdir|rd|del)\b(?=.*\s-r(ecurse)?\b)"
         r"(?=.*\s['\"]?([a-z]:[\\/]?|~[\\/]?|\$home|\$env:userprofile)['\"]?(\s|$))",
         "禁止刪除磁碟根目錄或家目錄"),
        ("push-protected",
         rf"\bgit\s+push\b.*(?<![\w/.-])({b})(?![\w/.-])",
         f"禁止直接推送到受保護分支（{'、'.join(branches)}），請開 PR"),
        ("push-force",
         r"\bgit\s+push\b.*\s(--force(?!-with-lease)|-f)(\s|$)",
         "禁止 git push --force；需要時改用 --force-with-lease，並先請人確認"),
        ("git-reset-hard",
         r"\bgit\s+reset\b.*--hard\b",
         "git reset --hard 會丟掉未提交的修改，請改用 git stash，或請人工執行"),
        ("git-clean",
         r"\bgit\s+clean\b.*\s-[a-zA-Z]*[fdx][a-zA-Z]*",
         "git clean 會永久刪除未追蹤的檔案，請人工確認後再執行"),
        ("pipe-to-shell",
         r"(?i)\b(curl|wget|iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^|]*\|\s*(sudo\s+)?(sh|bash|zsh|python3?|iex|Invoke-Expression)\b",
         "禁止下載後直接執行（curl | sh、irm | iex）"),
        ("read-secret",
         r"(?i)\b(cat|type|Get-Content|gc|less|more|head|tail|bat)\b[^|;&]*"
         r"(?<![\w.-])(\.env(?!\.(example|sample|template)\b)(\.[\w.-]+)?|id_rsa|id_ed25519|[\w.-]+\.pem|credentials\.json)(?![\w-])",
         "禁止用 Shell 讀取機密檔（.env、金鑰、憑證）"),
    ]


def load_config(cwd):
    path = os.path.join(cwd or ".", ".harness", "guard.json")
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def check(cmd, cfg):
    branches = cfg.get("protected_branches") or DEFAULT_BRANCHES
    disabled = set(cfg.get("disabled_rules") or [])
    rules = [r for r in build_rules(branches) if r[0] not in disabled]
    for extra in cfg.get("extra_rules") or []:
        rules.append(("extra", extra["pattern"], extra.get("reason", "專案規則禁止這個指令")))
    for _name, pattern, reason in rules:
        if re.search(pattern, cmd):
            return reason
    return None


def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    except ValueError:
        return 0
    cmd = (data.get("tool_input") or {}).get("command") or ""
    if not isinstance(cmd, str) or not cmd:
        return 0
    reason = check(cmd, load_config(data.get("cwd")))
    if reason:
        sys.stderr.write(f"[harness-kit] {reason}\n")
        sys.stderr.flush()
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
