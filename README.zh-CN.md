[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

# AI 音乐提示词模板

Songbounce 整理了 **40 组原创英文提示词**，其中 22 组带人声，18 组为纯器乐。每组都有创作目标、两种写法、推荐曲式和调整建议。可以直接复制，也可以离线检索和导出。

[浏览全部模板](examples/try.md) · [播客片头](examples/try.md#template-jazz-podcast) · [民谣对唱](examples/try.md#template-folk-duet) · [游戏循环配乐](examples/try.md#template-cozy-game)

## 让沙锤提前一段进场

打开 [92 BPM 原声民谣](examples/try.md#template-acoustic-folk)。两个版本都保留了指弹吉他、低音提琴和最后一遍副歌的和声。只改沙锤的进场时机。

- **A 版** 等到第二段主歌才加入沙锤。听听这个变化能否突出故事的转折。
- **B 版** 从第一段主歌就加入沙锤。比较歌手开口时的律动。如果听不清沙锤进场，试着写明 `dry shaker on the offbeats`，让它在弱拍上与指弹吉他交错。

在索引中点击模板名称查看两版提示词，点击 **Draft A** 列的链接可在 Songbounce 打开可编辑草稿。试 B 版时，只替换 **Idea**，其他设置保持不变。打开草稿不会自动生成音频。生成前请登录并确认积分消耗，别把私人歌词写进共享链接。

## 在本地查找模板

[下载并解压仓库](https://github.com/ai-song-generator/ai-music-prompt-templates/archive/refs/heads/main.zip)，在根目录使用 Python 3.9 或更高版本运行以下命令。检索和导出无需账号、API 密钥或额外依赖。

```sh
python3 catalog.py find --query "duet"
python3 catalog.py find --query "cinematic piano" --voice instrumental
python3 catalog.py find --bpm 84 --voice instrumental
python3 catalog.py find --similar-to jazz-podcast
```

- 用英文检索。检索范围包括名称和别名，例如 `lo-fi` 和 `lofi` 都能找到学习配乐。多个关键词需全部匹配，可以分布在不同字段。
- `--bpm 84` 选出建议速度范围包含 84 的模板。播客爵士的范围是 80–100 BPM，示例仍保持 88 BPM。
- `--similar-to` 在同一类别（人声或纯器乐）中，按速度范围、乐器和氛围推荐最多三个相近模板。
- `--query`、`--id`、`--similar-to` 三选一，也可以只用过滤条件。没找到结果时，先去掉速度限制，或把限定用途的 `--use` 换成跨字段的 `--query`。

## 复制到编辑器或导出歌词框架

```sh
python3 catalog.py find --id pop --format editor
python3 catalog.py find --id acoustic-folk --format editor --variation b
python3 catalog.py find --id acoustic-folk --format outline
```

`editor` 会分别列出 **Idea**、**Styles**、**Title** 和 **Instrumental** 开关。以 [Pop](examples/try.md#template-pop) 为例，把风格单独粘贴到 Styles，就能将 Idea 控制在 200 字符内。需要通用提示词时用 `--format copy`。只有 `copy` 和 `editor` 支持 `--variation b`，`--format url` 只输出 A 版草稿链接。

`outline` 一次只导出一组带人声的模板。把原创歌词填写在 `[Verse 1]`、`[Chorus]` 等标签下，段落之间留一行空白。纯器乐前奏可标记为 `[Instrumental Intro]`，空白人声段会触发检查警告。可以用 [Lyric Structure Tools](https://github.com/ai-song-generator/lyric-structure-tools) 离线检查，中文歌词建议使用 `--structure-only`。纯器乐的段落顺序见模板详情中的曲式。

## 数据与使用范围

[完整 JSON](dist/catalog.json) · [JSON Schema](dist/catalog.schema.json) · [逐行 JSON](dist/prompts.jsonl) · [CSV 表格](dist/prompts.csv) · [数据读取示例](guides/data.md)

程序接入时按 `id` 选取模板。A 版创意在 `editor.prompt`，B 版在 `variation`。需要两版和修改理由时，请使用完整数据包。`find --format json` 保留旧版搜索结果格式。

这里提供文字方案和[听感对比计划](guides/listening.md)，不含生成音频或实测评分。不同生成器对速度、配器和段落指令的响应可能不同。

[写作指南](guides/prompt-writing-guide.md) · [参与贡献](CONTRIBUTING.md) · [MIT 许可证](LICENSE)
