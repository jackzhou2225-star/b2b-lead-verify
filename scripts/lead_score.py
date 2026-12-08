#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""线索打分 / 分级 / 上榜理由生成器。

输入 CSV（UTF-8，表头见 examples/leads_sample.csv）：
  company, city, domain, evidence, sources, phone, role, uscc

打分规则（每条都可核对，输出会逐条打印加减项）：
  evidence=A +30 / B +18 / C +8
  sources>=4 +10 ; sources==3 +6 ; sources==2 +4
  phone=verified +25 / single -5 / conflict -20 / none -30
  role=decision|tech|purchase +15 ; role=other +5
  uscc 校验通过 +10

分级：>=70 A / >=45 B / 其余 C

用法：
  python lead_score.py --input examples/leads_sample.csv --top 5
  python lead_score.py --input examples/leads_sample.csv --json out.json
退出码：0 = 存在 A 级线索；1 = 无 A 级线索；2 = 用法错误
"""
import argparse
import csv
import json
import os
import re
import sys

C = "0123456789ABCDEFGHJKLMNPQRTUWXY"
W = [1, 3, 9, 27, 19, 26, 16, 17, 20, 29, 25, 13, 8, 24, 10, 30, 28]
IDX = {ch: i for i, ch in enumerate(C)}

EVIDENCE = {"A": 30, "B": 18, "C": 8}
PHONE = {"verified": 25, "single": -5, "conflict": -20, "none": -30}
ROLE_HIT = ("decision", "tech", "purchase")


def uscc_ok(code):
    code = (code or "").strip().upper()
    if len(code) != 18 or any(ch not in C for ch in code):
        return False
    s = sum(IDX[ch] * W[i] for i, ch in enumerate(code[:17]))
    r = 31 - (s % 31)
    r = 0 if r == 31 else r
    return C[r] == code[17]


def score_row(row):
    reasons = []
    pts = 0
    ev = (row.get("evidence") or "C").strip().upper()
    if ev in EVIDENCE:
        pts += EVIDENCE[ev]
        reasons.append("证据链%s+%d" % (ev, EVIDENCE[ev]))
    try:
        src = int(row.get("sources") or 0)
    except ValueError:
        src = 0
    if src >= 4:
        pts += 10
        reasons.append("多源%d+10" % src)
    elif src == 3:
        pts += 6
        reasons.append("多源3+6")
    elif src == 2:
        pts += 4
        reasons.append("双源2+4")
    else:
        reasons.append("单源0+0")
    ph = (row.get("phone") or "none").strip().lower()
    if ph in PHONE:
        pts += PHONE[ph]
        reasons.append("电话%s%+d" % (ph, PHONE[ph]))
    role = (row.get("role") or "other").strip().lower()
    if role in ROLE_HIT:
        pts += 15
        reasons.append("关键角色%s+15" % role)
    else:
        pts += 5
        reasons.append("角色other+5")
    if uscc_ok(row.get("uscc")):
        pts += 10
        reasons.append("USCC通过+10")
    else:
        reasons.append("USCC未通过+0")
    grade = "A" if pts >= 70 else ("B" if pts >= 45 else "C")
    return pts, grade, " ".join(reasons)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    if not os.path.exists(a.input):
        print("找不到输入文件: " + a.input)
        return 2
    with open(a.input, "r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        print("输入文件没有数据行")
        return 2

    scored = []
    for r in rows:
        pts, grade, reason = score_row(r)
        scored.append({"company": r.get("company", ""), "city": r.get("city", ""),
                       "domain": r.get("domain", ""), "score": pts,
                       "grade": grade, "reason": reason})
    scored.sort(key=lambda x: (-x["score"], x["company"]))

    top = scored[:a.top]
    print("| 排名 | 企业 | 城市 | 应用域 | 得分 | 级别 | 上榜理由 |")
    print("|---|---|---|---|---|---|---|")
    for i, s in enumerate(top, 1):
        print("| %d | %s | %s | %s | %d | %s | %s |"
              % (i, s["company"], s["city"], s["domain"], s["score"],
                 s["grade"], s["reason"]))
    cnt = {}
    for s in scored:
        cnt[s["grade"]] = cnt.get(s["grade"], 0) + 1
    print()
    print("SUMMARY | total=%d A=%d B=%d C=%d top=%d"
          % (len(scored), cnt.get("A", 0), cnt.get("B", 0), cnt.get("C", 0),
             len(top)))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump({"total": len(scored), "grades": cnt, "rows": scored},
                      fh, ensure_ascii=False, indent=2)
    return 0 if cnt.get("A", 0) > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
