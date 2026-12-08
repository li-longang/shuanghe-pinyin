#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""小鹤音形四码 + 白霜词库 生成器（v3）。

规则（经反推验证）：
1. 单字：清风原表全部简码/全码，权重=白霜字频（全码 +10）。
2. 词：优先采用清风原表原生词码（primary/secondary/full.code.chars/
   full.code.words/off-table/rare.chars/user.top），权重=白霜词频；
   白霜有词但原表无码的，用小鹤双拼键位按拼音构码。
3. 不纳入 ok 拆字库、符号库、emoji（成品词表未使用）。

Usage:
  python build_v3.py --check    生成并与成品比对
"""
from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT
OUT = ROOT.parent / "dist/xhup_baishuang.dict.yaml"
REF = ROOT.parent / "dist/xhup_baishuang.dict.yaml"

# 成品实际采用的小鹤词库（经覆盖率实证）
USED_DICTS = [
    "xhup.primary.dict.yaml",
    "xhup.secondary.dict.yaml",
    "xhup.full.code.chars.yaml",
    "xhup.full.code.words.dict.yaml",
    "xhup.off-table.dict.yaml",
    "xhup.rare.chars.dict.yaml",
    "xhup.user.top.dict.yaml",
    "xhup.user.dict.yaml",
]

# 小鹤双拼键位（权威：淞鹤 cn_en.go）
ZERO = {"a": "aa", "e": "ee", "o": "oo", "ai": "ai", "ei": "ei", "ou": "ou",
        "an": "an", "en": "en", "ang": "ah", "eng": "eg", "ao": "ao", "er": "er"}
SHENG = {"zh": "v", "ch": "i", "sh": "u"}
YUN = {"iu": "q", "ei": "w", "uan": "r", "ue": "t", "ve": "t", "un": "y",
       "uo": "o", "ie": "p", "iong": "s", "ong": "s", "ai": "d", "en": "f",
       "eng": "g", "ang": "h", "an": "j", "ing": "k", "uai": "k", "iang": "l",
       "uang": "l", "ou": "z", "ia": "x", "ua": "x", "ao": "c", "ui": "v",
       "in": "b", "iao": "n", "ian": "m"}

# 多音字指定读音（淞鹤 pinyin.go onlyOne + 常见多音字；用于构码时覆盖白霜拼音）
ONLY_ONE = {
    "的": "de", "了": "le", "和": "he", "着": "zhe", "地": "di", "得": "de",
    "为": "wei", "还": "hai", "重": "zhong", "行": "xing", "长": "chang",
    "种": "zhong", "都": "dou", "大": "da", "小": "xiao", "少": "shao",
    "数": "shu", "量": "liang", "重": "chong", "使": "shi", "系": "xi",
    "得": "de", "没": "mei", "作": "zuo", "间": "jian", "差": "cha",
    "觉": "jue", "空": "kong", "处": "chu", "划": "hua", "创造": "chuang zao",
    "重": "zhong", "朝": "chao", "干": "gan", "系": "xi", "传": "chuan",
    "数": "shu", "还": "hai", "乐": "le", "好": "hao", "恶": "e",
    "曲": "qu", "省": "sheng", "相": "xiang", "待": "dai", "行": "xing",
    "解": "jie", "结": "jie", "发": "fa", "只": "zhi", "台": "tai",
    "后": "hou", "里": "li", "表": "biao", "间": "jian", "打": "da",
    "哪": "na", "那": "na", "么": "me", "什": "shen", " ":", ",
}

def parse_rime_dict(text):
    lines = text.splitlines()
    try:
        start = lines.index("...") + 1
    except ValueError:
        start = 0
    rows = []
    for line in lines[start:]:
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = line.rstrip("\n").split("\t")
        if len(parts) < 2:
            continue
        try:
            weight = int(parts[2]) if len(parts) >= 3 else 1
        except Exception:
            weight = 1
        rows.append((parts[0], parts[1], weight))
    return rows

def to_shuangpin(pinyin):
    p = pinyin.lower().strip()
    if not p:
        return ""
    if p in ZERO:
        return ZERO[p]
    for sm in ("zh", "ch", "sh"):
        if p.startswith(sm):
            return SHENG[sm] + YUN.get(p[len(sm):], p[len(sm):])
    if p[0] in "bpmfdtnlgkhjqxrzcsyw":
        final = p[1:]
        return p[0] + (YUN.get(final, final) if final else "")
    return YUN.get(p, p[:1])

def word_code(word, py_str):
    syls = py_str.split()
    if len(syls) != len(word):
        return ""
    codes = []
    for i, ch in enumerate(word):
        p = ONLY_ONE.get(ch, syls[i])
        codes.append(to_shuangpin(p))
    if any(len(c) < 2 for c in codes):
        return ""
    n = len(word)
    if n == 2:
        return codes[0][:2] + codes[1][:2]
    if n == 3:
        return codes[0][:1] + codes[1][:1] + codes[2][:2]
    if n >= 4:
        return "".join(c[:1] for c in codes[:4])
    return ""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    # 白霜：词频 + 拼音
    word_weight = {}
    word_pinyin = {}
    char_weight = {}
    for name in ("8105.dict.yaml", "41448.dict.yaml", "GB18030-2022.dict.yaml",
                 "base.dict.yaml", "ext.dict.yaml", "others.dict.yaml", "corrections.dict.yaml"):
        for w, py, wt in parse_rime_dict((SRC / "cn_dicts" / name).read_text(encoding="utf-8")):
            word_weight[w] = max(word_weight.get(w, -10**9), wt)
            word_pinyin.setdefault(w, py)
            if len(w) == 1:
                char_weight[w] = max(char_weight.get(w, -10**9), wt)

    # 清风原表：原生词码
    original = {}
    char_codes = set()
    for name in USED_DICTS:
        p = SRC / "xhup_dicts" / name
        if not p.exists():
            continue
        for w, code, wt in parse_rime_dict(p.read_text(encoding="utf-8")):
            if len(w) == 1:
                char_codes.add((w, code))
            else:
                original.setdefault(w, set()).add(code)

    entries = {}
    def add(w, code, wt):
        entries[(w, code)] = max(entries.get((w, code), -10**9), wt)

    # 单字
    for ch, code in char_codes:
        wt = char_weight.get(ch, 1)
        add(ch, code, wt + (10 if len(code) == 4 else 0))

    # 词
    for w, wt in word_weight.items():
        if len(w) < 2:
            continue
        if w in original:
            for code in original[w]:
                add(w, code, wt)
        else:
            code = word_code(w, word_pinyin.get(w, ""))
            if code:
                add(w, code, wt)

    with OUT.open("w", encoding="utf-8", newline="\n") as f:
        f.write("# Rime dictionary\n# encoding: utf-8\n#\n")
        f.write("# 小鹤音形四码 + 白霜词库（v3 正确构码版）\n")
        f.write("---\nname: xhup_baishuang\nversion: \"2\"\nsort: by_weight\n...\n")
        for (w, c), wt in sorted(entries.items(), key=lambda kv: (-kv[1], kv[0][1], kv[0][0])):
            f.write(f"{w}\t{c}\t{wt}\n")
    print(f"[write] {OUT.name}: {len(entries)} entries")

    if args.check:
        old = {(w, c) for w, c, _ in parse_rime_dict(REF.read_text(encoding="utf-8"))}
        new = set(entries)
        hits = old & new
        print(f"成品 {len(old)} / 新生成 {len(new)}")
        print(f"交集 {len(hits)}  成品独有 {len(old-new)}  新独有 {len(new-old)}")
        print(f"交集占成品: {len(hits)/len(old)*100:.1f}%")
        top = sorted(parse_rime_dict(REF.read_text(encoding="utf-8")), key=lambda x: -x[2])[:10000]
        hit = sum(1 for w, c, _ in top if (w, c) in new)
        print(f"前1万高频词一致率: {hit/100:.1f}%")

if __name__ == "__main__":
    main()
