#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
技能包自检 / 可复现 Demo (zzu-college-playbook)

一键体检：验证文件完整性、统计内容规模、冒烟测试内置工具，输出体检报告。
用法：在技能根目录运行  python scripts/selfcheck.py

这也是一条"可复现 Demo"路径：任何人装好后跑一次，即可确认技能可正常加载与运行。
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = "3.1.1"
DATA_BASE = "2026-09"

REQUIRED = [
    "SKILL.md",
    "README.md",
    "CHANGELOG.md",
    "references/00-zzu-overview.md",
    "references/01-zzu-policies.md",
    "references/02-campus-life.md",
    "references/03-medicine-track.md",
    "references/04-faq.md",
    "references/05-crossschool-template.md",
    "references/06-roadmap.md",
    "references/07-freshman-kit.md",
    "examples/output-samples.md",
    "examples/test-cases.md",
    "scripts/gpa_calculator.py",
    "scripts/review_planner.py",
    "scripts/treasure_box.py",
    "scripts/selfcheck.py",
]

SMOKE = [
    (["scripts/gpa_calculator.py", "--courses", "高数,5,85", "英语,4,78"], "绩点计算"),
    (["scripts/review_planner.py", "--days", "7", "--hours", "5", "--courses", "生化,3,背书"], "复习计划"),
    (["scripts/treasure_box.py", "--category", "医学"], "宝藏盲盒"),
]


def run(args):
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    p = subprocess.run([sys.executable] + args, cwd=ROOT, capture_output=True, text=True, env=env)
    return p.returncode == 0, (p.stdout or "")[-200:].strip()


def main():
    print("=" * 46)
    print(f"郑大通关全攻略 Skill · 自检报告")
    print(f"版本 {VERSION} · 数据核验基准 {DATA_BASE}")
    print("=" * 46)
    ok, warn = 0, 0

    # 1) 文件完整性
    missing = [f for f in REQUIRED if not os.path.exists(os.path.join(ROOT, f))]
    if missing:
        warn += 1
        print(f"[WARN] 缺少文件 {len(missing)} 个：{', '.join(missing)}")
    else:
        ok += 1
        print(f"[PASS] 文件完整性：{len(REQUIRED)} 个必需文件全部存在")

    # 2) 内容规模统计
    faq_path = os.path.join(ROOT, "references/04-faq.md")
    faq_n = 0
    if os.path.exists(faq_path):
        with open(faq_path, encoding="utf-8") as f:
            faq_n = len(re.findall(r"^\d+\.\s+\*\*", f.read(), re.M))
    print(f"[INFO] 内容规模：FAQ {faq_n} 条 · references {len([f for f in os.listdir(os.path.join(ROOT,'references')) if f.endswith('.md')])} 个 · examples 2 个 · scripts 4 个")

    # 3) 工具冒烟测试
    for args, label in SMOKE:
        ok_run, out = run(args)
        if ok_run and out:
            ok += 1
            print(f"[PASS] {label}：运行成功")
        else:
            warn += 1
            print(f"[WARN] {label}：运行异常（{out[:100]}）")

    # 4) 结论
    print("-" * 46)
    if warn:
        print(f"体检完成：{ok} 项通过，{warn} 项告警 → 请修复后重新运行")
        return 1
    print(f"体检完成：{ok} 项全部通过 → 技能包结构完整、工具可运行")
    print("演示建议：直接在 WorkBuddy 提问体验，或打开 examples/output-samples.md 对照回答口径。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
