#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
考试月复习计划生成器 (zzu-college-playbook)

按"三轮法"为多门科目生成倒计时复习计划:
  第一轮 过框架(章节大标题/思维导图) → 第二轮 背重点(划范围+真题考点) → 第三轮 只刷真题错题。
排期规则: 学分高、难度大、出分早的科目优先; 背书类科目穿插卡片自测与口诀。

用法示例:
  python scripts/review_planner.py --days 14 --hours 5 --courses "生化,5,背书" "马原,3,背书" "英语,2,刷题"
  python scripts/review_planner.py --days 7 --hours 6 --courses "生理,4,混合"
  python scripts/review_planner.py --help
"""
import argparse
import sys

PRIORITY = {"刷题": 3, "混合": 2, "背书": 1}  # 刷题类通常更吃时间, 排前面做


def parse_courses(items):
    courses = []
    for item in items:
        parts = [p.strip() for p in item.split(",")]
        if len(parts) != 3:
            sys.exit(f"参数格式错误: {item!r}（应为 名称,学分,类型，类型=背书/刷题/混合）")
        name, credit_raw, ctype = parts
        try:
            credit = float(credit_raw)
        except ValueError:
            sys.exit(f"学分须为数字: {item!r}")
        if ctype not in PRIORITY:
            sys.exit(f"类型须为 背书/刷题/混合: {item!r}")
        courses.append({"name": name, "credit": credit, "type": ctype})
    # 权重 = 学分×2 + 类型优先级; 学分高、刷题类排前
    courses.sort(key=lambda c: -(c["credit"] * 2 + PRIORITY[c["type"]]))
    return courses


def plan(courses, days, hours):
    seg1 = max(1, int(days * 0.35))   # 第一轮 过框架
    seg2 = max(1, int(days * 0.35))   # 第二轮 背重点
    seg3 = days - seg1 - seg2          # 第三轮 刷题错题(至少1天)
    if seg3 < 1:
        seg2 -= 1
        seg3 = 1
    lines = []
    lines.append(f"总时长: {days} 天 × 每天 {hours} 小时")
    lines.append("")
    lines.append(f"【第一轮 过框架】第 1–{seg1} 天（每天先把框架搭起来，别急着背细节）")
    for c in courses:
        tip = "拉章节思维导图主干" if c["type"] == "背书" else ("近三年真题先各做半套摸题型" if c["type"] == "刷题" else "框架+扫一遍往年考点分布")
        lines.append(f"  · {c['name']}（{c['credit']:g} 学分/{c['type']}）：{tip}")
    lines.append("")
    lines.append(f"【第二轮 背重点】第 {seg1+1}–{seg1+seg2} 天（老师划的范围优先，其次真题考点）")
    for c in courses:
        if c["type"] == "背书":
            tip = "口诀+卡片自测，睡前默写当日要点"
        elif c["type"] == "刷题":
            tip = "分题型精做，整理错题本"
        else:
            tip = "背诵清单 + 每两天一套限时练习"
        lines.append(f"  · {c['name']}：{tip}")
    lines.append("")
    lines.append(f"【第三轮 冲刺】第 {seg1+seg2+1}–{days} 天（只刷真题和错题，不再啃新内容）")
    for c in courses:
        lines.append(f"  · {c['name']}：真题第二遍 + 错题重做；最后一天留一套整体回顾")
    lines.append("")
    lines.append("⚠️ 计划为通用模板，请按实际课程表与个人强弱项微调；别通宵，睡够 7 小时背书效率更高。")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="考试月三轮复习计划生成器")
    ap.add_argument("--days", type=int, required=True, help="距离考试的天数")
    ap.add_argument("--hours", type=float, required=True, help="每天可投入复习的小时数")
    ap.add_argument("--courses", nargs="+", required=True,
                    help='科目列表，每项 "名称,学分,类型"，类型=背书/刷题/混合')
    args = ap.parse_args()
    if args.days < 3:
        sys.exit("天数至少 3 天才有三轮意义；时间紧建议只保留真题冲刺。")
    if args.hours <= 0:
        sys.exit("每天小时数须大于 0。")
    courses = parse_courses(args.courses)
    print(plan(courses, args.days, args.hours))


if __name__ == "__main__":
    main()
