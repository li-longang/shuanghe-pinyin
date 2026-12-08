#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建版完整校验。"""
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
checks = []

def chk(name, ok, detail=""):
    checks.append((name, ok, detail))
    print(f"[{'OK  ' if ok else 'FAIL'}] {name}" + (f"  {detail}" if detail else ""))

# 1. 词表完整性
dict_path = DIST / "xhup_baishuang.dict.yaml"
entries = bad = 0
code_lens = {}
for line in dict_path.open(encoding="utf-8"):
    parts = line.rstrip("\n").split("\t")
    if len(parts) >= 3 and parts[0] and not parts[0].startswith("#"):
        entries += 1
        code_lens[len(parts[1])] = code_lens.get(len(parts[1]), 0) + 1
    elif line.strip() and not line.startswith(("#", "---", "...", "name:", "version:", "sort:")):
        bad += 1
chk("词表条目数 >= 60万", entries >= 600000, f"{entries} 条")
chk("词表格式异常行 = 0", bad == 0, f"{bad} 行")
chk("编码长度分布合理", all(1 <= k <= 4 for k in code_lens), str(dict(sorted(code_lens.items()))))

# 2. 方案配置
schema = (DIST / "xhup_baishuang.schema.yaml").read_text(encoding="utf-8")
chk("四码定长 max_code_length: 4", bool(re.search(r"max_code_length:\s*4", schema)))
chk("不自动上屏 auto_select: false", bool(re.search(r"auto_select:\s*false", schema)))
chk("用户词库开启", "enable_user_dict: true" in schema)
chk("分号次选已删", "accept: semicolon" not in schema)
chk("分号已移出 alphabet", ";'" not in re.search(r'alphabet:\s*"([^"]+)"', schema).group(1))
chk("每页 6 候选", bool(re.search(r"page_size:\s*6", schema)))
seg_lines = [l for l in schema.splitlines() if l.strip() and not l.strip().startswith("#")]
si = next(i for i, l in enumerate(seg_lines) if "name: short_hints" in l)
seg = "\n".join(seg_lines[si:si + 3])
chk("简码提示无 reset:1", "reset: 1" not in seg)

# 3. default.yaml
default = (DIST / "default.yaml").read_text(encoding="utf-8")
chk("无 /n bug", not bool(re.search(r"^\s*[\w.-]+\s*:\s*/n\b", default, re.M)))
save = re.search(r"save_options:(.*?)(?=\n  \w|\n\w)", default, re.S).group(0)
chk("save_options 含 short_hints", "short_hints" in save)
chk("save_options 含 simplification", "simplification" in save)
chk("快捷键指向 simplification", "toggle: simplification" in default)
chk("无 traditionalization 残留", "traditionalization" not in default)

# 4. Lua 组件
import re as _re
lua_refs = set(_re.findall(r"lua_\w+@\*?([\w/]+)", schema))
lua_files = [f"lua/{r}.lua" if "/" in r else f"lua/xhup/{r}.lua" for r in lua_refs]
lua_ok = all((DIST / f).exists() for f in lua_files)
chk("Lua 引用链完整", lua_ok, f"{len(lua_refs)} 引用")

# 5. opencc
json_files = ["s2tw.json", "short_hints.json"]
ocd2_files = ["STPhrases.ocd2", "STCharacters.ocd2", "TWVariants.ocd2"]
oc_ok = all((DIST / "opencc" / f).exists() for f in json_files + ocd2_files + ["short_hints.txt"])
chk("opencc 依赖齐全", oc_ok, f"{len(json_files+ocd2_files)+1} 文件")

# 6. 反查
rev = (DIST / "xhup_reverse.dict.yaml").read_text(encoding="utf-8")
rev_entries = sum(1 for l in rev.splitlines() if "\t" in l and not l.startswith("#"))
chk("反查词库存在", rev_entries > 1000, f"{rev_entries} 条")

print()
ok = sum(1 for _, o, _ in checks if o)
print(f"结果: {ok}/{len(checks)} 通过")
if ok != len(checks):
    raise SystemExit(1)
