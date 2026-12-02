#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
绩点估算工具 (zzu-college-playbook)

输入课程(名称,学分,成绩) => 输出:
  1) 平均学分绩点 (通用 5.0 制: 课程绩点 = 成绩/10 - 5, <60 记 0)
  2) 加权平均分

用法示例:
  python scripts/gpa_calculator.py --courses "高数,5,85" "英语,4,78" "思修,2,92"
  python scripts/gpa_calculator.py --list-rule

⚠️ 注意: 本工具为"估算", 公式为全国通行口径; 各校(含郑大)绩点细则请以教务部
   公布与教务系统显示为准。五级制换算默认: 优秀=95 良好=85 中等=75 及格=65 不及格=45,
   可用 --letter-mode 开启。
"""
import argparse
import sys

FIVE_GRADE_MAP = {"优秀": 95, "良好": 85, "中等": 75, "及格": 65, "不及格": 45, "优": 95, "良": 85, "中": 75}


def to_score(raw: str) -> float:
    """把输入转成百分制分数。支持数字或五级制汉字。"""
    s = raw.strip()
    try:
        return float(s)
    except ValueError:
        pass
    if s in FIVE_GRADE_MAP:
        return float(FIVE_GRADE_MAP[s])
    raise ValueError(f"无法识别的成绩: {raw!r}（支持数字或 优秀/良好/中等/及格/不及格）")


def course_gpa(score: float) -> float:
    if score < 60:
        return 0.0
    return round(score / 10 - 5, 1)


def parse_courses(items):
    courses = []
    for item in items:
        parts = [p.strip() for p in item.split(",")]
        if len(parts) != 3:
            sys.exit(f"参数格式错误: {item!r}（应为 名称,学分,成绩）")
        name, credit, score_raw = parts
        credit = float(credit)
        if credit <= 0:
            sys.exit(f"学分必须为正数: {item!r}")
        courses.append((name, credit, to_score(score_raw)))
    return courses


def main():
    ap = argparse.ArgumentParser(description="绩点估算工具（5.0 制通用口径，非官方）")
    ap.add_argument("--courses", nargs="+", default=[],
                    help='课程列表，每项 "名称,学分,成绩"，如 "高数,5,85"')
    ap.add_argument("--list-rule", action="store_true", help="打印计算规则说明")
    args = ap.parse_args()

    if args.list_rule:
        print("计算规则（通用 5.0 制，非官方口径）：")
        print("  课程绩点 = 成绩/10 − 5（成绩<60 记 0，满分绩点 5.0）")
        print("  平均学分绩点 = Σ(课程绩点×学分) ÷ Σ学分")
        print("  加权平均分 = Σ(成绩×学分) ÷ Σ学分")
        print("⚠️ 各校细则以教务部公布与教务系统显示为准。")
        return
    if not args.courses:
        ap.error("请提供 --courses 或 --list-rule")

    courses = parse_courses(args.courses)
    total_credits = sum(c for _, c, _ in courses)
    gpa_sum = sum(course_gpa(s) * c for _, c, s in courses)
    weighted_sum = sum(s * c for _, c, s in courses)

    print("课程明细：")
    for name, credit, score in courses:
        print(f"  {name:<8} 学分{credit:g} 成绩{score:g} → 课程绩点 {course_gpa(score):.1f}")
    print("-" * 40)
    print(f"平均学分绩点 (GPA)：{gpa_sum / total_credits:.2f}")
    print(f"加权平均分       ：{weighted_sum / total_credits:.2f}")
    print("⚠️ 以上为估算，最终以教务系统显示为准。")


if __name__ == "__main__":
    main()
