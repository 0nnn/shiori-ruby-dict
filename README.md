# shiori-ruby-dict

Shiori 播放器的社区日语歌词注音（Furigana / Ruby）词库与无原文 MinHash 索引仓库。

## 设计原则
- **不含版权歌词原文**：仓库仅保存单曲元数据、32 维 3-gram MinHash 指纹（不可逆）与注音词条规则。
- **简繁日新字体自动容错**：客户端本地采用 1:1 简繁日新字体折叠匹配，兼容腾讯系等简体汉字歌词源。
- **零侵入叠加**：Shiori 拉取并缓存在本地，渲染前非侵入式叠加注音，不修改音频文件与本地 `.lrc`。

## 词条格式（`songs/<slug>.txt`）

```text
# title: 群青
# artist: YOASOBI
# duration: 248
# minhash: <可选，使用 scripts/fingerprint.py 生成的 256 位十六进制指纹>
# ---
嗚呼=ああ
知らず知らず=しらずしらず
(この)生物=せいぶつ
生物@2=いきもの
```

### 语法说明
1. **全局词条**：`漢字=かな`（无歧义直接全曲生效）。
2. **显式上下文锚点**：`(前缀)目标(后缀)=かな`，支持单侧如 `(この)生物=せいぶつ` 或 `生物(は)=せいぶつ`，括号内仅用于定位上下文、**不会**被标上注音。
   - 日文全角 `（）` 按普通歌词字面匹配；若需匹配字面半角括号，使用 `\(` / `\)` 转义。
3. **跨行出现次序**：`生物@1=せいぶつ` / `生物@2=いきもの`（可与上下文锚点组合，如 `(この)生物@2=せいぶつ`）。

## 贡献流程
1. 在 `songs/` 下新建或修改 `<artist-title>.txt`。
2. （可选，推荐）本地用你的 `.lrc` 生成不可逆指纹并填入 `# minhash:`：
   ```bash
   python3 scripts/fingerprint.py path/to/song.lrc
   ```
3. 本地验证并生成索引：
   ```bash
   python3 scripts/build_index.py
   ```
4. 提交 PR，GitHub Actions 会自动校验格式并在合入 `main` 后更新 `dist/index.min.json`。
   - 贡献规范：请勿在 PR 或词条中包含完整歌词行、译文或 `.lrc` 文件，上下文锚点仅保留用于消歧的 1–3 个字符。

## 版权声明与移除通道 / Copyright & Takedown

- 本仓库仅收录公开曲目元数据、单向不可逆指纹与孤立词汇读音映射，**不托管、不分发任何受版权保护的歌词原文、音频或译文**，仅供个人非商业学习与本地播放器注音辅助使用。
- 如权利人认为本仓库中的任何条目侵犯了您的合法权益，请提交 [Issue](https://github.com/0nnn/shiori-ruby-dict/issues) 说明对应曲目与文件，我们将在核实后第一时间移除。

> This repository stores only factual track metadata, irreversible MinHash fingerprints, and isolated word-to-kana reading entries. It does **not** host or distribute copyrighted lyrics, translations, or audio files. If you are a rights holder and would like any entry removed, please open an [Issue](https://github.com/0nnn/shiori-ruby-dict/issues) and it will be taken down promptly.

## 许可协议 / License

本仓库词库数据采用 [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](LICENSE) 协议发布，允许在署名且非商业用途的前提下自由使用、分享与修改。

