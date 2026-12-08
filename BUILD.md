# 构建说明（开发者）

本文件记录词表的生成方式、验证数据与版本修复记录。使用者请先看 `README.md`。

## 来源

2026-12-03 用两个官方上游源包从头重做：

- `白霜拼音.zip` — 雾凇/白霜词库上游，提供 `cn_dicts/`（词目 + 词频 + 拼音）
- `淞鹤拼音.zip` — 小鹤音形上游（清风便携版 v1.26.9c 的 Rime 化），提供 `xhup_dicts/`（编码）

两个源包体积较大（43MB + 18MB），仅本地留档，已通过 `.gitignore` 排除，不随仓库分发。解压后的词库文件在 `tools/` 下。

## 目录结构

```
xhup-rebuild/
├── README.md                    产品介绍（使用者看这个）
├── BUILD.md                     本文件（开发者看这个）
├── LICENSE / THIRD_PARTY_NOTICES.md
├── tools/
│   ├── build_v3.py              生成脚本（修正构码版）
│   ├── cn_dicts/                7 个白霜源库（词频/拼音）
│   └── xhup_dicts/              15 个清风词库文件（编码）
├── dist/                        可部署产物（Windows 小狼毫）
│   ├── xhup_baishuang.dict.yaml 词表（619,123 条）
│   ├── xhup_baishuang.schema.yaml  方案（不自动上屏）
│   ├── xhup_reverse.*           反查词库与方案
│   ├── default.yaml / key_bindings.yaml / punctuation.yaml / symbols.yaml
│   ├── opencc/                  6 个繁简/简码提示依赖
│   └── lua/xhup/                6 个 Lua 组件
```

## 构码逻辑

1. **原表词码优先**：清风 `primary/secondary/full.code.chars/full.code.words/
   off-table/rare.chars/user.top` 里已有的词，直接用原生词码（含简码 sy/zj 等）。
2. **权威双拼键位**：原表没有的词，用淞鹤项目 `cn_en.go` 里的小鹤双拼键位表，
   按白霜词库的拼音列构词码（2 字 = a+b，3 字 = a₁b₁c，4 字+ = a₁b₁c₁d₁）。
3. **多音字**：白霜拼音列本身已标注词中读音（如「重 chong」），优先采用；
   另有一张 `onlyOne` 表处理常见多音字。
4. **权重**：一律取白霜词频，与原表词码无关。
5. **排除**：`xhup.ok`（8.8 万拆字库）、符号库、emoji 不纳入——旧成品词表也没用它们。

这套逻辑修正了旧脚本 `build_xhup_baishuang.py` 的构码 bug：旧脚本对白霜里有、清风原表没有的词，用「每个字取最长码的前两位」硬拼，例如「一万」——「万」最长码 `moap`，取 `mo` 拼成 `yimo`，而清风原表实际是 `yiwj`。这产生了一批权重为 0、永远选不到的错误候选，污染词表。

## 验证结果

| 项目 | 数值 |
|---|---|
| 新词表条目 | 619,123 |
| 旧成品词表条目 | 622,822 |
| 与旧版交集（同词同码） | 592,075 |
| 前 1 万高频词编码一致率 | 96.6% |
| 差异性质 | 主要是去掉了旧版权重 0 的构码错误候选 |

用全部本地源（15 源文件）离线运行，无需联网。

## 重新生成

```bash
cd tools
python build_v3.py            # 生成到 ../dist/xhup_baishuang.dict.yaml
python build_v3.py --check    # 生成并与旧版成品比对一致率
```

## 版本修复记录

这几项修复都已包含在 `dist/` 的现有文件中。

- **v2 · 部署后中文打不出来**：旧 `default.yaml` 的 `schema_list` 列了 11 个方案，但包里只有一个方案文件，Rime 尝试激活第一项 `rime_frost`（文件不存在）失败，导致无方案可用。v2 将 `schema_list` 收敛为唯一方案，`config_version` 升到 0.52。
- **v3 · 自带皮肤用不了**：旧 schema 写死 `style/color_scheme: crane`，schema 级设置覆盖了全局皮肤菜单。v3 移除该强制指定，皮肤交回全局菜单管理。
- **v4 · 中文标点变英文半角**：旧 schema 的 `ascii_punct` 残留 `reset: 0`，与 `default.yaml` 的 `save_options` 记忆配置冲突。v4 移除该 reset。
- **v5 · 标点问题的真正根因**：读运行日志发现 `punctuator.cc:32 missing punctuation mapping`，根因是 schema 结构错误——`punctuator` 和 `switches` 被嵌套在 `schema:` 段内。Rime 要求这些段必须顶格，否则标点映射读不到、所有开关失效。v5 将两段提升到文件顶层，并把标点映射直接内联进 schema（不再依赖本版本 librime 已不支持的 `import_preset: default`）。

## 与旧包的关系

这是全新一条线，与之前的 `rime-hybrid/`、小狼毫同步版/完全修正版/精简版并存，互不覆盖。词表重新生成，配置沿用完全修正版（A1/A3/A4 全部优化）。
