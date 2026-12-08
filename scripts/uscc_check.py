#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""统一社会信用代码（GB32100-2015）校验位体检。

用途：对名单中的 18 位统一社会信用代码逐条验真。
  · 通过 = 代码结构自洽（不等于企业存在，但可排除抄错与随手编造）
  · 不通过 = 必有错（抄错一位 / 张冠李戴 / 编造）→ 必须回查，不许进榜
另提供「最近合法码」修复建议：单字符替换能命中校验位的，给出候选。

用法：
  python uscc_check.py --file examples/leads_sample.csv
  python uscc_check.py --code 91320400MA1AB12XYA
  python uscc_check.py --dir ./data --json out.json

退出码：0 = 全部通过；1 = 存在不通过；2 = 用法或读取错误
"""
import argparse
import json
import os
import re
import sys

C = "0123456789ABCDEFGHJKLMNPQRTUWXY"   # 31 个字符（无 I O S V Z）
W = [1, 3, 9, 27, 19, 26, 16, 17, 20, 29, 25, 13, 8, 24, 10, 30, 28]
IDX = {ch: i for i, ch in enumerate(C)}

PAT = re.compile(r"\b([0-9A-HJ-NPQRTUWXY]{2}\d{6}[0-9A-HJ-NPQRTUWXY]{9}[0-9A-HJ-NPQRTUWXY])\b")
DEPT1 = set("123456789AYN")
DEPT2 = set("123456789")


def checksum17(first17):
    """返回前 17 位对应的合法校验位字符"""
    s = 0
    for i, ch in enumerate(first17):
        s += IDX[ch] * W[i]
    r = 31 - (s % 31)
    return "0" if r == 31 else C[r]


def check(code):
    """返回 (ok, err, suggestions)"""
    code = code.strip().upper()
    if len(code) != 18:
        return False, "长度不是 18 位（实际 %d 位）" % len(code), []
    bad = [ch for ch in code if ch not in C]
    if bad:
        return False, "含非法字符 %s（GB32100 字符集无 I O S V Z）" % "".join(sorted(set(bad))), []
    if code[0] not in DEPT1:
        return False, "第 1 位登记管理部门代码不在合法取值内", []
    if code[1] not in DEPT2:
        return False, "第 2 位机构类别代码不在合法取值内", []
    if not code[2:8].isdigit():
        return False, "第 3-8 位行政区划应为 6 位数字", []
    want = checksum17(code[:17])
    if want == code[17]:
        return True, None, []
    sug = []
    for pos in range(18):
        for ch in C:
            if ch == code[pos]:
                continue
            cand = code[:pos] + ch + code[pos + 1:]
            if checksum17(cand[:17]) == cand[17]:
                sug.append(cand)
    return False, "校验位不符（应为 %s）" % want, sug[:5]


def iter_codes(args, files):
    for c in args.code or []:
        yield ("--code", c)
    for f in files:
        try:
            with open(f, "rb") as fh:
                text = fh.read().decode("utf-8", "replace")
        except OSError as exc:
            yield (f, "读取失败: %s" % exc)
            continue
        for i, line in enumerate(text.splitlines(), 1):
            for m in PAT.finditer(line):
                yield ("%s:%d" % (f, i), m.group(1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", action="append", default=[], help="扫描文件（可重复）")
    ap.add_argument("--code", action="append", default=[], help="直接给代码（可重复）")
    ap.add_argument("--dir", default="", help="扫描目录下全部文本文件")
    ap.add_argument("--json", default="", help="结果写入 JSON")
    a = ap.parse_args()

    files = list(a.file)
    if a.dir and os.path.isdir(a.dir):
        for dp, _dn, fn in os.walk(a.dir):
            for f in fn:
                if os.path.splitext(f)[1].lower() in (".md", ".csv", ".txt", ".json"):
                    files.append(os.path.join(dp, f))
    if not files and not a.code:
        print("用法: python uscc_check.py --file <文件> | --code <18位代码> | --dir <目录>")
        return 2

    rows = []
    total = ok = 0
    for loc, code in iter_codes(a, files):
        if loc.startswith("读取失败"):
            continue
        total += 1
        passed, err, sug = check(code)
        if passed:
            ok += 1
        rows.append({"location": loc, "code": code, "ok": passed,
                     "error": err, "suggestions": sug})
        print("%s | %s | %s" % ("OK " if passed else "BAD", code,
                                "结构自洽" if passed else err))
        if sug:
            print("      修复候选: " + ", ".join(sug))
    print("SUMMARY | total=%d ok=%d bad=%d pass_rate=%s"
          % (total, ok, total - ok,
             ("%.1f%%" % (100.0 * ok / total)) if total else "n/a"))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump({"total": total, "ok": ok, "rows": rows}, fh,
                      ensure_ascii=False, indent=2)
    return 0 if total and total == ok else 1


if __name__ == "__main__":
    sys.exit(main())
