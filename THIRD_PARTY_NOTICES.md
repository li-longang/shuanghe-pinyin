# 第三方致谢与许可

本方案由以下上游项目的数据派生，保留各自署名与许可。

## 词库与方案来源

- **白霜拼音 rime-frost / rime-ice**（提供词目、词频、拼音，`cn_dicts/`）
  - 作者：gaboolic、iDvel 及贡献者
  - 许可：GPL-3.0
  - https://github.com/gaboolic/rime-frost
  - https://github.com/iDvel/rime-ice

- **淞鹤拼音 rime-crane**（提供小鹤音形编码，`xhup_dicts/`）
  - 作者：kchen0x 及贡献者
  - 许可：CC BY-SA 4.0
  - https://github.com/kchen0x/rime-crane

- **OpenCC**（繁简转换数据，`opencc/`）
  - 作者：BYVoid 及贡献者
  - 许可：Apache-2.0
  - https://github.com/BYVoid/OpenCC

更细的字表来源（如 8105 通规字表、THUOCL、腾讯词向量等）见上述上游项目各自的声明文件。

## 本项目的修改与许可

本项目的修改部分——词库重新构码（原表词码优先 + 权威双拼键位构词码）、方案配置调整、生成脚本 `build_v3.py`——同样以 **GPL-3.0** 授权，详见根目录的 `LICENSE`。

之所以整体采用 GPL-3.0：成品词库派生自 GPL-3.0 的白霜数据，按该许可要求整体须以相同许可授权；淞鹤的 CC BY-SA 4.0 与 GPLv3 兼容。这也是 rime-ice 生态的通行做法。

## 小鹤音形编码说明

小鹤音形（双拼 + 鹤形）由何海峰（小鹤）设计。本项目仅使用其编码规则与词表数据，编码规则本身的权利归原作者所有。
