[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md)

# AI作曲用プロンプト集

Songbounce がまとめた **40種類のオリジナル作例**です。歌もの22件、インスト18件を収録しました。各作例には英語のプロンプトが2案あり、曲の構成、アレンジの狙い、思いどおりに仕上がらないときの調整方法を確認できます。

[全作例を見る](examples/try.md) · [ポッドキャストのオープニング](examples/try.md#template-jazz-podcast) · [フォークのデュエット](examples/try.md#template-folk-duet) · [ゲーム用のループ曲](examples/try.md#template-cozy-game)

[6組の聴き比べプラン（英語）](guides/six-comparisons.md) · 12件の入力とランダムな番号を付けた空の記録表をオフラインで用意します。音声は生成しません。

## シェイカーの入りを変えてみる

[92 BPM のアコースティックフォーク](examples/try.md#template-acoustic-folk)では、指弾きのギター、ウッドベース、最後のサビのハモりをそのままに、シェイカーが入るタイミングだけを変えます。

- **A案**は2番の歌い出しから。物語の展開が伝わるか、1番との違いを聴いてみましょう。
- **B案**は1番の歌い出しから。最初のひと言のリズムに注目してみてください。シェイカーが埋もれる場合は、`dry shaker on the offbeats` と指定して、ギターの合間に裏拍が聴こえるかを確かめます。

一覧で作例名を選ぶと両案を比較できます。**Open draft** 欄で **A** または **B** を選ぶと、その案を Songbounce の下書きとして開けます。開いただけで音声が生成されることはありません。生成前にログインして必要なクレジット数を確認し、共有するリンクには非公開の歌詞を含めないでください。

## 手元で検索する

[ZIP をダウンロード](https://github.com/ai-song-generator/ai-music-prompt-templates/archive/refs/heads/main.zip)して展開し、`catalog.py` のあるフォルダから Python 3.9 以降で実行します。検索や書き出しはオフラインで動作し、追加パッケージ、アカウント、API キーは不要です。

```sh
python3 catalog.py find --query "フォークデュエット"
python3 catalog.py find --query "ピアノ" --voice instrumental
python3 catalog.py find --query "ポッドキャスト" --id jazz-podcast
python3 catalog.py find --bpm 84 --voice instrumental
python3 catalog.py find --similar-to jazz-podcast
```

- `--query` では日本語、中国語、スペイン語、英語のキーワードを使えます。`ピアノ`、`钢琴`、`piano` で試してみてください。作例ごとに登録してある別名が異なり、プロンプト本文は英語です。インストだけなら `--voice instrumental`、歌ものだけなら `--voice vocal` を指定します。
- `--bpm 84` は推奨範囲に84を含む作例を探します。ポッドキャスト用のジャズは80〜100 BPM が目安で、プロンプト自体は88 BPM のままです。
- `--similar-to` は歌の有無が同じ作例を対象に、テンポの範囲、楽器、雰囲気の共通点から最大3件を提案します。
- `--query` と `--id` を組み合わせると、特定の作例が検索語に一致するか確認できます。`--similar-to` はどちらとも併用できません。該当する作例がなければテンポの指定を外すか、用途に限って探す `--use` を `--query` に替えてみてください。

## プロンプトと歌詞の構成を書き出す

```sh
python3 catalog.py find --id pop --format editor
python3 catalog.py find --id acoustic-folk --format editor --variation b
python3 catalog.py find --id acoustic-folk --variation b --format url
python3 catalog.py find --id acoustic-folk --format outline
```

`editor` は **Idea**、**Styles**、**Title**、**Instrumental** の設定を項目ごとに表示します。[Pop の作例](examples/try.md#template-pop)ではスタイルを別欄に貼り付けると、Idea が200文字以内に収まります。汎用のプロンプト全文は `--format copy` で、下書きへのリンクは `--format url` で取得できます。いずれの形式でも標準はA案です。`--variation b` を追加するとB案を取得できます。

`outline` では歌ものを1件だけ指定してください。`[Verse 1]` や `[Chorus]` の下に自作の歌詞を書き、セクションの間に空行を入れます。歌のない前奏には `[Instrumental Intro]` を使います。空の歌唱パートはチェック時に警告が出ます。日本語の歌詞は [Lyric Structure Tools](https://github.com/ai-song-generator/lyric-structure-tools) の `--structure-only` で構成を確認できます。インスト曲の構成は各作例の冒頭を参照してください。

## データと利用範囲

[全件の JSON](dist/catalog.json) · [JSON Schema](dist/catalog.schema.json) · [JSONL](dist/prompts.jsonl) · [CSV](dist/prompts.csv) · [データの読み込み例](guides/data.md)

プログラムからは `id` で作例を選びます。A案の本文は `editor.prompt`、B案は `variation` にあります。両案と変更の意図を取得するには全件の JSON を使ってください。`find --format json` は従来の検索結果の形式を維持しています。

収録しているのは文章による作例と[聴き比べの手順](guides/listening.md)です。生成音源や試聴による評価は含みません。テンポ、編成、構成の反映具合は生成ツールや設定によって異なります。

[プロンプトの書き方](guides/prompt-writing-guide.md) · [コントリビューションガイド](CONTRIBUTING.md) · [MIT ライセンス](LICENSE)
