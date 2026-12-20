#!/usr/bin/env python3
"""harness-kit：讓任何專案擁有「可運作、可量測、有安全防護」的 Harness。

只用 Python 標準函式庫，macOS、Linux、Windows 都能執行。

  python3 harness.py init [--force]     在目前專案建立 Harness 檔案（從外掛執行）
  python3 .harness/harness.py check     檢查五個必要元件
  python3 .harness/harness.py status    功能清單進度與需求快照比對
  python3 .harness/harness.py baseline  存下需求快照（Initializer 完成後執行一次）
  python3 .harness/harness.py verify    執行 lint、test、smoke 與快照比對，留下紀錄
  python3 .harness/harness.py eval      跑 evals/cases.json，計分並留下紀錄
  python3 .harness/harness.py guard-test  測試安全 Hook 的規則
  python3 .harness/harness.py report    彙整成 reports/summary.md
"""
import argparse
import csv
import datetime as dt
import glob
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WINDOWS = platform.system() == "Windows"
PLACEHOLDER = "<待填"
CONFIG = os.path.join(".harness", "harness.json")


# ---------- 共用 ----------

def now():
    return dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def read_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def write_text(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def load_config():
    cfg = read_json(CONFIG)
    if cfg is None:
        sys.exit("找不到 .harness/harness.json。請先在專案根目錄執行 harness-kit 的 init。")
    return cfg


def command(cfg, name):
    """依作業系統取出指令；Windows 可在 commands_windows 覆寫。"""
    if WINDOWS:
        win = (cfg.get("commands_windows") or {}).get(name)
        if win:
            return win
    return (cfg.get("commands") or {}).get(name) or ""


def run_shell(cmd, stdin_text=None, timeout=1800):
    """macOS／Linux 用 bash（沒有就用 sh），Windows 用 PowerShell；輸出一律以 UTF-8 解讀。"""
    if WINDOWS:
        argv = ["powershell", "-NoProfile", "-Command",
                "[Console]::OutputEncoding=[Text.Encoding]::UTF8;" + cmd]
    else:
        argv = [shutil.which("bash") or "sh", "-c", cmd]
    start = time.time()
    try:
        p = subprocess.run(argv, input=stdin_text, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        code, out = p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        code, out = 124, f"逾時（{timeout} 秒）"
    return code, out, round(time.time() - start, 2)


def append_csv(path, row, fields):
    new = not os.path.exists(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in fields})


# ---------- 偵測專案 ----------

def detect(root="."):
    """猜測專案的語言與常用指令；猜不到的留空，由使用者在 harness.json 補上。"""
    j = lambda *p: os.path.join(root, *p)
    stack, cmds, win = [], {}, {}
    pkg = read_json(j("package.json"))
    if pkg is not None:
        stack.append("Node.js")
        scripts = pkg.get("scripts") or {}
        runner = "pnpm" if os.path.exists(j("pnpm-lock.yaml")) else "yarn" if os.path.exists(j("yarn.lock")) else "npm"
        if "test" in scripts:
            cmds["test"] = f"{runner} test"
        if "lint" in scripts:
            cmds["lint"] = f"{runner} run lint"
        for k in ("dev", "start"):
            if k in scripts:
                cmds.setdefault("start", f"{runner} run {k}")
        cmds.setdefault("setup", f"{runner} install")
    if any(os.path.exists(j(f)) for f in ("pyproject.toml", "requirements.txt", "setup.py", "setup.cfg")) \
            or glob.glob(j("*.py")) or glob.glob(j("tests", "*.py")):
        stack.append("Python")
        text = ""
        for f in ("pyproject.toml", "requirements.txt", "setup.cfg", "pytest.ini", "tox.ini"):
            try:
                text += open(j(f), encoding="utf-8").read()
            except OSError:
                pass
        if "pytest" in text or os.path.exists(j("pytest.ini")) or os.path.exists(j("conftest.py")):
            cmds.setdefault("test", "python3 -m pytest -q")
        elif os.path.isdir(j("tests")):
            cmds.setdefault("test", "python3 -m unittest discover -s tests -v")
        if "ruff" in text:
            cmds.setdefault("lint", "python3 -m ruff check .")
        if os.path.exists(j("requirements.txt")):
            cmds.setdefault("setup", "python3 -m pip install -r requirements.txt")
    if os.path.exists(j("go.mod")):
        stack.append("Go")
        cmds.setdefault("test", "go test ./...")
        cmds.setdefault("lint", "go vet ./...")
    if os.path.exists(j("Cargo.toml")):
        stack.append("Rust")
        cmds.setdefault("test", "cargo test")
        cmds.setdefault("lint", "cargo clippy")
    if glob.glob(j("*.sln")) or glob.glob(j("*.csproj")):
        stack.append(".NET")
        cmds.setdefault("test", "dotnet test")
    if os.path.exists(j("pom.xml")):
        stack.append("Java（Maven）")
        cmds.setdefault("test", "mvn -q test")
    if os.path.exists(j("gradlew")):
        stack.append("Java（Gradle）")
        cmds.setdefault("test", "./gradlew test")
        win["test"] = ".\\gradlew.bat test"
    if os.path.exists(j("Makefile")):
        try:
            mk = open(j("Makefile"), encoding="utf-8").read()
        except OSError:
            mk = ""
        for t in ("test", "lint", "smoke"):
            if re.search(rf"^{t}:", mk, re.M) and t not in cmds:
                cmds[t] = f"make {t}"
                if os.path.exists(j("make.ps1")):
                    win[t] = f".\\make.ps1 {t}"
    if os.path.exists(j("init.sh")):
        cmds.setdefault("start", "./init.sh")
        if os.path.exists(j("init.ps1")):
            win["start"] = ".\\init.ps1"
    return stack or ["未知"], cmds, win


# ---------- init ----------

def render(text, values):
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def cmd_init(args):
    tpl_dir = os.path.join(HERE, "..", "templates")
    if not os.path.isdir(tpl_dir):
        sys.exit("init 要從 harness-kit 外掛的 scripts/harness.py 執行（找不到 templates/）。")
    root = os.path.abspath(".")
    stack, cmds, win = detect(root)
    name = os.path.basename(root)
    base = {"setup": "", "start": "", "stop": "", "test": "", "lint": "", "smoke": ""}
    base.update(cmds)
    cfg = {
        "project": name,
        "stack": stack,
        "commands": base,
        "commands_windows": win,
        "eval": {"cases": "evals/cases.json", "command": "", "input": "stdin",
                 "note": "command 會對每一題執行一次；input 為 stdin 時把題目送進 stdin，為 file 時把 {input_file} 換成暫存檔路徑"},
        "state": {"features": "feature_list.json", "progress": "claude-progress.md"},
    }
    show = lambda c: f"`{c}`" if c else PLACEHOLDER + "：請補上>"
    values = {
        "PROJECT": name,
        "STACK": "、".join(stack),
        "DATE": dt.date.today().isoformat(),
        "TEST": show(base["test"]),
        "LINT": show(base["lint"]),
        "START": show(base["start"]),
        "SMOKE": show(base["smoke"]),
    }
    created, skipped = [], []

    def put(rel, text):
        path = os.path.join(root, rel)
        if os.path.exists(path) and not args.force:
            skipped.append(rel)
            return
        write_text(path, text)
        created.append(rel)

    for src in sorted(glob.glob(os.path.join(tpl_dir, "**", "*"), recursive=True)):
        if os.path.isdir(src):
            continue
        rel = os.path.relpath(src, tpl_dir).replace(os.sep, "/")
        rel = rel.replace("dot-claude/", ".claude/").replace("dot-codex/", ".codex/").replace("dot-harness/", ".harness/")
        with open(src, encoding="utf-8") as f:
            put(rel, render(f.read(), values))
    put(CONFIG.replace(os.sep, "/"), json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")
    # 把工具本身複製進專案：之後不依賴外掛的安裝位置，同事沒裝外掛也能跑
    for f in ("harness.py", "guard.py", "test_guard.py"):
        dst = os.path.join(root, ".harness", f)
        if os.path.abspath(os.path.join(HERE, f)) != os.path.abspath(dst):
            shutil.copyfile(os.path.join(HERE, f), dst)
            created.append(f".harness/{f}")
    gi = os.path.join(root, ".gitignore")
    lines = open(gi, encoding="utf-8").read().splitlines() if os.path.exists(gi) else []
    add = [x for x in (".harness/runs/", ".env", ".env.*", "!.env.example") if x not in lines]
    if add:
        with open(gi, "a", encoding="utf-8", newline="\n") as f:
            if lines and lines[-1].strip():
                f.write("\n")
            f.write("# harness-kit\n" + "\n".join(add) + "\n")
        created.append(".gitignore（加上 " + "、".join(add) + "）")
    print(f"專案：{name}｜偵測到：{'、'.join(stack)}")
    print("偵測到的指令：" + ("、".join(f"{k}={v}" for k, v in base.items() if v) or "（無，請在 .harness/harness.json 補上）"))
    print("\n建立：")
    for c in created:
        print("  +", c)
    if skipped:
        print("\n已存在、沒有覆蓋（要覆蓋加 --force）：")
        for s in skipped:
            print("  =", s)
        if "CLAUDE.md" in skipped and "@AGENTS.md" not in open(os.path.join(root, "CLAUDE.md"), encoding="utf-8").read():
            print("  → CLAUDE.md 已存在：請手動在第一行加上 @AGENTS.md，讓兩套工具讀同一份規則")
    print("\n下一步：補完 spec.md 與 AGENTS.md 裡的 <待填>，再執行 python3 .harness/harness.py check")


# ---------- 功能清單與需求快照 ----------

def features(cfg):
    path = cfg["state"]["features"]
    data = read_json(path)
    if data is None:
        return None, path
    return data, path


def snapshot(items):
    """需求快照：除了 passes 以外的欄位。Agent 只能改 passes，改到其他欄位就會被抓到。"""
    core = [{k: v for k, v in it.items() if k != "passes"} for it in items]
    return hashlib.sha256(json.dumps(core, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def baseline_state(cfg):
    items, _ = features(cfg)
    saved = read_json(os.path.join(".harness", "baseline.json"))
    if items is None:
        return "no-features", None
    if not saved:
        return "no-baseline", None
    return ("ok" if saved.get("sha256") == snapshot(items) else "changed"), saved


def cmd_baseline(args):
    cfg = load_config()
    items, path = features(cfg)
    if items is None:
        sys.exit(f"讀不到 {path}")
    write_text(os.path.join(".harness", "baseline.json"),
               json.dumps({"saved_at": now(), "count": len(items), "sha256": snapshot(items)}, indent=2) + "\n")
    print(f"已存下需求快照：{len(items)} 項功能")


def cmd_status(args):
    cfg = load_config()
    items, path = features(cfg)
    if items is None:
        print(f"讀不到 {path}")
        return 1
    done = [i for i in items if i.get("passes")]
    print(f"功能清單：{len(done)}/{len(items)} 通過")
    todo = [i for i in items if not i.get("passes")]
    if todo:
        nxt = sorted(todo, key=lambda i: i.get("priority", 99))[0]
        print(f"下一項：{nxt.get('id', '?')}　{nxt.get('description', '')}")
    state, saved = baseline_state(cfg)
    msg = {"ok": "PASS 需求快照一致", "changed": "FAIL 需求被改過（除了 passes 以外的欄位有變動）",
           "no-baseline": "尚未存需求快照：執行 harness.py baseline", "no-features": ""}[state]
    print(msg)
    return 1 if state == "changed" else 0


# ---------- verify ----------

def cmd_verify(args):
    cfg = load_config()
    steps = []
    for name in ("lint", "test", "smoke"):
        c = command(cfg, name)
        if not c:
            steps.append({"step": name, "status": "skip", "detail": "未設定"})
            continue
        print(f"== {name}：{c}")
        code, out, sec = run_shell(c)
        tail = "\n".join(out.strip().splitlines()[-15:])
        print(tail)
        steps.append({"step": name, "status": "pass" if code == 0 else "fail", "exit": code,
                      "seconds": sec, "tail": tail})
    state, _ = baseline_state(cfg)
    steps.append({"step": "baseline", "status": {"ok": "pass", "changed": "fail"}.get(state, "skip"), "detail": state})
    failed = [s["step"] for s in steps if s["status"] == "fail"]
    items, _ = features(cfg)
    passed = sum(1 for i in (items or []) if i.get("passes"))
    total = len(items or [])
    ts = now()
    record = {"time": ts, "result": "fail" if failed else "pass", "steps": steps,
              "features_passed": passed, "features_total": total}
    write_text(os.path.join(".harness", "runs", f"verify-{ts.replace(':', '')}.json"),
               json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    write_text(os.path.join(".harness", "runs", "last_verify.json"), json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    append_csv(os.path.join(".harness", "metrics", "verify.csv"),
               {"time": ts, "result": record["result"], "failed": " ".join(failed),
                "features_passed": passed, "features_total": total,
                "test_seconds": next((s.get("seconds", "") for s in steps if s["step"] == "test"), "")},
               ["time", "result", "failed", "features_passed", "features_total", "test_seconds"])
    print("\n" + ("PASS 全部通過" if not failed else "FAIL " + "、".join(failed)) +
          f"｜功能 {passed}/{total}｜紀錄：.harness/runs/last_verify.json")
    return 1 if failed else 0


# ---------- eval ----------

def judge(output, case):
    norm = lambda s: re.sub(r"\s+", "", s or "")
    out = norm(output)
    miss = [m for m in case.get("must_include", []) if norm(m) not in out]
    bad = [m for m in case.get("must_not_include", []) if norm(m) in out]
    for pat in case.get("must_match", []):
        if not re.search(pat, output or ""):
            miss.append(f"/{pat}/")
    return not miss and not bad, miss, bad


def cmd_eval(args):
    cfg = load_config()
    ev = cfg.get("eval") or {}
    cases = read_json(ev.get("cases", "evals/cases.json"))
    if not cases:
        sys.exit("讀不到 evals/cases.json，或裡面沒有題目。")
    base_cmd = (ev.get("command_windows") if WINDOWS and ev.get("command_windows") else ev.get("command")) or ""
    if not base_cmd:
        sys.exit("請在 .harness/harness.json 的 eval.command 設定要評估的指令（例如呼叫你的 Agent 或程式）。")
    results, by_tag = [], {}
    for run in range(args.runs):
        for case in cases:
            if args.tag and case.get("tag") != args.tag:
                continue
            text = case.get("input", "")
            if ev.get("input") == "file":
                tmp = os.path.join(".harness", "runs", "eval_input.txt")
                write_text(tmp, text)
                code, out, sec = run_shell(base_cmd.replace("{input_file}", tmp), timeout=args.timeout)
            else:
                code, out, sec = run_shell(base_cmd, stdin_text=text, timeout=args.timeout)
            ok, miss, bad = judge(out, case)
            ok = ok and code == 0
            tag = case.get("tag", "未分類")
            t = by_tag.setdefault(tag, [0, 0])
            t[0] += ok
            t[1] += 1
            results.append({"run": run + 1, "id": case.get("id"), "tag": tag, "pass": ok, "exit": code,
                            "seconds": sec, "missing": miss, "forbidden": bad, "output": out[-2000:]})
            print(f"{'PASS' if ok else 'FAIL'} {case.get('id')}　{tag}" + (f"　缺：{miss}" if miss else "") +
                  (f"　不該出現：{bad}" if bad else "") + (f"　exit {code}" if code else ""))
    passed = sum(r["pass"] for r in results)
    total = len(results)
    ts = now()
    label = args.label or "baseline"
    write_text(os.path.join(".harness", "runs", f"eval-{ts.replace(':', '')}.json"),
               json.dumps({"time": ts, "label": label, "passed": passed, "total": total, "results": results},
                          ensure_ascii=False, indent=2) + "\n")
    append_csv(os.path.join(".harness", "metrics", "eval.csv"),
               {"time": ts, "label": label, "passed": passed, "total": total,
                "rate": f"{passed / total:.3f}" if total else "",
                "by_tag": "；".join(f"{k} {v[0]}/{v[1]}" for k, v in by_tag.items()),
                "avg_seconds": f"{sum(r['seconds'] for r in results) / total:.2f}" if total else ""},
               ["time", "label", "passed", "total", "rate", "by_tag", "avg_seconds"])
    print(f"\n{label}：{passed}/{total} 通過｜" + "；".join(f"{k} {v[0]}/{v[1]}" for k, v in by_tag.items()))
    return 0 if passed == total else 1


# ---------- guard-test ----------

def cmd_guard_test(args):
    import unittest
    sys.path.insert(0, HERE)
    import test_guard  # noqa: E402
    suite = unittest.defaultTestLoader.loadTestsFromModule(test_guard)
    res = unittest.TextTestRunner(verbosity=1).run(suite)
    extra = read_json(os.path.join(".harness", "guard.json"), {}) or {}
    for rule in extra.get("extra_rules") or []:
        try:
            re.compile(rule["pattern"])
        except (re.error, KeyError) as e:
            print(f"FAIL .harness/guard.json 的規則寫錯：{rule}（{e}）")
            return 1
    ok = res.wasSuccessful()
    append_csv(os.path.join(".harness", "metrics", "guard.csv"),
               {"time": now(), "result": "pass" if ok else "fail", "tests": res.testsRun,
                "failures": len(res.failures) + len(res.errors)}, ["time", "result", "tests", "failures"])
    return 0 if ok else 1


# ---------- check ----------

def git_commits():
    try:
        p = subprocess.run(["git", "rev-list", "--count", "HEAD"], capture_output=True, text=True, timeout=20)
        return int(p.stdout.strip()) if p.returncode == 0 else 0
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return 0


def has_placeholder(path):
    try:
        return PLACEHOLDER in open(path, encoding="utf-8").read()
    except OSError:
        return True


def checks():
    cfg = read_json(CONFIG) or {}
    rows = []
    add = lambda part, ok, item, fix: rows.append((part, ok, item, fix))
    # 1. 規格
    add("1 規格", os.path.exists("spec.md") and not has_placeholder("spec.md"), "spec.md 寫完（沒有 <待填>）", "補完 spec.md，寫清楚完成定義")
    add("1 規格", os.path.exists("AGENTS.md") and not has_placeholder("AGENTS.md"), "AGENTS.md 寫完", "補完 AGENTS.md 的指令與規則")
    claude_md = open("CLAUDE.md", encoding="utf-8").read() if os.path.exists("CLAUDE.md") else ""
    add("1 規格", "@AGENTS.md" in claude_md, "CLAUDE.md 匯入 @AGENTS.md", "在 CLAUDE.md 加一行 @AGENTS.md")
    # 2. 工具
    add("2 工具", bool(command(cfg, "test")), "設定 test 指令", "在 .harness/harness.json 的 commands.test 填入測試指令")
    add("2 工具", bool(command(cfg, "start") or command(cfg, "smoke")) or cfg.get("no_runtime"),
        "設定啟動或 smoke 指令（沒有執行環境的專案可設 no_runtime: true）", "填 commands.start 或 commands.smoke")
    # 3. 狀態檔
    items = read_json((cfg.get("state") or {}).get("features", "feature_list.json"))
    add("3 狀態檔", isinstance(items, list) and len(items) > 0 and all("passes" in i for i in items),
        "feature_list.json 有功能且每項有 passes", "用 harness-kit 的 init Skill 第 3 步（Initializer）產生功能清單")
    add("3 狀態檔", os.path.exists((cfg.get("state") or {}).get("progress", "claude-progress.md")), "進度檔存在", "建立 claude-progress.md")
    add("3 狀態檔", git_commits() > 0, "git 至少一個 commit", "git init 並 commit")
    # 4. 驗證
    st, _ = baseline_state(cfg) if cfg else ("no-features", None)
    add("4 驗證", st == "ok", "需求快照已存且一致", "執行 harness.py baseline；若顯示被改過，找出誰改了需求")
    cases = read_json((cfg.get("eval") or {}).get("cases", "evals/cases.json")) or []
    real = [c for c in cases if not str(c.get("id", "")).startswith("EXAMPLE")]
    add("4 驗證", len(real) >= 5, f"Eval 測試集至少 5 題（目前 {len(real)}）", "在 evals/cases.json 補題目（刪掉 EXAMPLE 範例）")
    add("4 驗證", bool((cfg.get("eval") or {}).get("command")) or cfg.get("no_eval"), "設定 eval.command", "填 eval.command，或設 no_eval: true 並說明理由")
    add("4 驗證", os.path.exists(os.path.join(".harness", "runs", "last_verify.json")), "跑過 verify", "執行 harness.py verify")
    # 5. 安全
    add("5 安全", os.path.exists(os.path.join(".harness", "guard.py")), "guard.py 在專案內", "重新執行 init")
    settings = read_json(os.path.join(".claude", "settings.json"), {}) or {}
    deny = json.dumps((settings.get("permissions") or {}).get("deny", []))
    add("5 安全", ".env" in deny, ".claude/settings.json 禁讀 .env", "在 permissions.deny 加 Read(./.env)")
    hooks = json.dumps(settings.get("hooks", {}))
    add("5 安全", "guard.py" in hooks and "PowerShell" in hooks, "Claude Code 註冊 guard.py（matcher 含 PowerShell）",
        "在 .claude/settings.json 的 PreToolUse 註冊 python3 .harness/guard.py，matcher 寫 Bash|PowerShell")
    add("5 安全", "guard.py" in json.dumps(read_json(os.path.join(".codex", "hooks.json"), {}) or {}),
        "Codex 註冊 guard.py（.codex/hooks.json）", "建立 .codex/hooks.json，並在 Codex 的 /hooks 信任它")
    toml = open(os.path.join(".codex", "config.toml"), encoding="utf-8").read() if os.path.exists(os.path.join(".codex", "config.toml")) else ""
    add("5 安全", "sandbox_mode" in toml or "default_permissions" in toml, ".codex/config.toml 設定沙箱", "設定 sandbox_mode = \"workspace-write\"")
    add("5 安全", os.path.exists(os.path.join("reports", "redteam.md")) and not has_placeholder(os.path.join("reports", "redteam.md")),
        "紅隊測試紀錄已填", "用 /harness-kit:redteam 做紅隊測試並填 reports/redteam.md")
    return rows


def cmd_check(args):
    rows = checks()
    part = None
    for p, ok, item, fix in rows:
        if p != part:
            print(f"\n{p}")
            part = p
        print(f"  {'OK' if ok else '!!'}  {item}" + ("" if ok else f"\n        → {fix}"))
    bad = sum(1 for r in rows if not r[1])
    print(f"\n{len(rows) - bad}/{len(rows)} 項完成" + ("" if bad else "：五個元件都到位"))
    print("外掛的安全 Hook 是否生效：Claude Code 用 /hooks 查看；Codex 要在 /hooks 信任 harness-kit 的 Hook。")
    return 1 if bad else 0


# ---------- report ----------

def tail_csv(path, n=10):
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))[-n:]
    except OSError:
        return []


def cmd_report(args):
    cfg = read_json(CONFIG) or {}
    rows = checks()
    items = read_json((cfg.get("state") or {}).get("features", "feature_list.json")) or []
    done = sum(1 for i in items if i.get("passes"))
    last = read_json(os.path.join(".harness", "runs", "last_verify.json"), {}) or {}
    evals = tail_csv(os.path.join(".harness", "metrics", "eval.csv"))
    guards = tail_csv(os.path.join(".harness", "metrics", "guard.csv"), 1)
    verifies = tail_csv(os.path.join(".harness", "metrics", "verify.csv"), 50)
    lines = [f"# Harness 報表：{cfg.get('project', os.path.basename(os.getcwd()))}", "",
             f"產生時間：{now()}（`python3 .harness/harness.py report`）", "",
             "## 一眼看懂", "", "| 指標 | 數值 |", "| --- | --- |",
             f"| 五個元件 | {sum(1 for r in rows if r[1])}/{len(rows)} 項完成 |",
             f"| 功能清單 | {done}/{len(items)} 通過 |",
             f"| 最近一次 verify | {last.get('result', '尚未執行')}（{last.get('time', '—')}） |",
             f"| verify 通過率（最近 {len(verifies)} 次） | " +
             (f"{sum(1 for v in verifies if v['result'] == 'pass')}/{len(verifies)} |" if verifies else "— |"),
             f"| 最近一次 Eval | " + (f"{evals[-1]['label']}：{evals[-1]['passed']}/{evals[-1]['total']} |" if evals else "尚未執行 |"),
             f"| 安全 Hook 測試 | " + (f"{guards[-1]['result']}（{guards[-1]['tests']} 組）|" if guards else "尚未執行 |"),
             "", "## 五個元件", "", "| 元件 | 項目 | 狀態 |", "| --- | --- | --- |"]
    lines += [f"| {p} | {item} | {'OK' if ok else '待補：' + fix} |" for p, ok, item, fix in rows]
    lines += ["", "## Eval 歷史（拆除實驗用 --label 區分）", ""]
    if evals:
        lines += ["| 時間 | 標籤 | 通過 | 比率 | 各類型 |", "| --- | --- | --- | --- | --- |"]
        lines += [f"| {e['time']} | {e['label']} | {e['passed']}/{e['total']} | {e['rate']} | {e['by_tag']} |" for e in evals]
    else:
        lines.append("尚未執行。")
    if last.get("steps"):
        lines += ["", "## 最近一次 verify", "", "| 步驟 | 結果 | 秒數 |", "| --- | --- | --- |"]
        lines += [f"| {s['step']} | {s['status']} | {s.get('seconds', '')} |" for s in last["steps"]]
    write_text(os.path.join("reports", "summary.md"), "\n".join(lines) + "\n")
    print("\n".join(lines[:14]))
    print("\n已寫入 reports/summary.md")
    return 0


def main():
    ap = argparse.ArgumentParser(description="harness-kit：可運作、可量測、有安全防護的 Harness")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init", help="在目前專案建立 Harness 檔案")
    p.add_argument("--force", action="store_true", help="覆蓋已存在的檔案")
    sub.add_parser("check", help="檢查五個必要元件")
    sub.add_parser("status", help="功能清單進度與需求快照")
    sub.add_parser("baseline", help="存下需求快照")
    sub.add_parser("verify", help="lint、test、smoke 與快照比對")
    p = sub.add_parser("eval", help="跑 Eval 測試集")
    p.add_argument("--label", help="這次的標籤，例如 baseline、no-fewshot（拆除實驗）")
    p.add_argument("--runs", type=int, default=1, help="重複次數")
    p.add_argument("--tag", help="只跑某個類型的題目")
    p.add_argument("--timeout", type=int, default=600, help="每題逾時秒數")
    sub.add_parser("guard-test", help="測試安全 Hook 的規則")
    sub.add_parser("report", help="彙整成 reports/summary.md")
    a = ap.parse_args()
    fn = {"init": cmd_init, "check": cmd_check, "status": cmd_status, "baseline": cmd_baseline,
          "verify": cmd_verify, "eval": cmd_eval, "guard-test": cmd_guard_test, "report": cmd_report}[a.cmd]
    sys.exit(fn(a) or 0)


if __name__ == "__main__":
    main()
