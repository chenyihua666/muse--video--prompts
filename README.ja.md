# Meta Muse Video プロンプト集（205本）＆ $0.037/秒 API・キャラ固定ガイド

[English](README.md) · [简体中文](README.zh-CN.md) · **日本語** · [Português (BR)](README.pt-BR.md) · [動画付きWebギャラリー (apimodels.app)](https://apimodels.app/muse-video-prompts) · [コスト計算機＆検索ページ (GitHub Pages)](https://apimodels.github.io/muse-video-prompts/)

Meta の Muse AI ファミリーの動画生成モデル **Muse Video (`muse-video`)** で実際に生成され、X（旧Twitter）で公開された **205 本の実戦プロンプト**（68名のクリエイター・全文収録・出典リンク付き）と、セルフサーブ API / ノーコード Playground / Creator MCP から **1秒あたり $0.037** で呼び出すための実装リファレンスです。

> **重要な前提（公式 API について）**：Meta は Muse Video の一般開発者向けセルフサーブ API を公開していません。[APIMODELS (`apimodels.app`)](https://apimodels.app/ja/models/muse-video) では Meta アカウント不要で、REST API（`POST /v1/video/generations`）、ブラウザ Playground、および Claude Desktop / Cursor / Cherry Studio 対応の [Creator MCP (`/mcp`)](https://apimodels.app/ja/mcp) から従量課金（**$0.037 / リクエスト秒**、失敗タスクは **$0.00**）で利用できます。

---

## 1. 30日間・2,768リクエストの本番稼働ベンチマークと料金体系

APIMODELS 本番ゲートウェイにおける直近30日間の `muse-video` 実測テレメトリと課金仕様です（詳細レビュー：[Meta Muse Video API 実測ベンチマーク](https://apimodels.app/muse-video-review)）：

| 項目 | 仕様・実測値 | 実装上のポイント |
| --- | --- | --- |
| **モデル ID** | `muse-video` | エンドポイント：`POST https://api.apimodels.app/v1/video/generations` |
| **秒単価** | **$0.037 / リクエスト整数秒** | 4秒 `$0.148`・5秒 `$0.185`・10秒 `$0.37`・15秒 `$0.555`・20秒 `$0.74`（新規登録 `$0.20` 無料枠で5秒音声付き動画をお試し可能） |
| **キャラ固定・参照画像** | 先頭フレーム1枚（`image_url`）**または** 参照画像1〜4枚（`images`） | **参照画像の追加料金 $0.00**。顔アップ＋三面図の2枚渡しで別シーンでも同一人物を維持（同時指定は HTTP 400） |
| **解像度・画角・音声** | `720p` 固定（`16:9` 1280×720 / `9:16` 720×1280）・24fps | 映像と同時に環境音・BGM・自然な英語セリフ（リップシンク）を生成 |
| **ステップ尺の切り上げボーナス** | 出力尺は `5 / 6 / 8 / 10 / 15 / 20` 秒の固定ステップ | `duration: 4`（`$0.148`）は **5.0秒** 納品（実質 **$0.0296/秒**）、`duration: 11`（`$0.407`）は **15.0秒** 納品（実質 **$0.0271/秒**） |
| **30日間実測成功率・速度** | **94.5%**（2,616成功 / 2,768件）・中央値 **116秒** | 失敗・モデレーション拒否時は **$0.00**（自動返金） |

---

## 2. 100本×10秒（720p・音声付き）バッチ生成コスト比較

| モデル | 720p 秒単価 | 100本×10秒 合計 | キャラ・フレーム制御 | 使い分けの目安 |
| --- | ---: | ---: | --- | --- |
| **Meta Muse Video (`muse-video`)** | **$0.037/秒** | **$37.00** | 先頭1枚 または キャラ参照1〜4枚（無料） | **720p 縦型リール・Vlog・固定キャラ英語セリフ動画の主力（Kling比 76.4% 削減）** |
| **Alibaba HappyWan (`happywan`)** | $0.09〜$0.10/秒（480P $0.045〜$0.05） | $90.00〜$100.00 | 最大70素材参照＋1080P動画編集・延長 | 21〜45秒の長尺マルチカット・既存動画の人物差替・1080P納品 |
| **Kling 4.0 (`kling-4.0`)** | $0.157/秒 | $157.00 | 最大10キーフレーム＋`@Subject` | 開始・中間・終了フレームを厳密指定する1080pアクション |
| **Grok Video 1.5 Lite** | $0.015/秒（480p $0.010） | $15.00 | テキスト または 先頭画像1枚 | 複数枚のキャラ設定図を使わない高速ラフ量産 |

- 詳細比較＆マルチモデル自動ルーティング実装：[Muse Video vs HappyWan vs Kling 4.0 100本コスト比較](https://apimodels.app/muse-video-vs-happywan-vs-kling-4)
- 4枚キャラ固定＆秒単位セリフプロンプト実践ガイド：[Meta Muse Video 開発者＆クリエイターガイド](https://apimodels.app/muse-video-guide)

---

## 3. Python ゼロ依存クイックスタート（2枚キャラ固定＋英語セリフ）

リポジトリ同梱の [`starter/muse_video_quickstart.py`](starter/muse_video_quickstart.py) をそのまま実行できます：

```bash
export APIMODELS_API_KEY="sk-your-key"
python3 starter/muse_video_quickstart.py
```

または `curl` で1リクエスト送信：

```bash
curl -X POST https://api.apimodels.app/v1/video/generations \
  -H "Authorization: Bearer $APIMODELS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "muse-video",
    "prompt": "Handheld 9:16 smartphone POV at a sunlit wooden cafe table. Keep the exact woman from the reference images. 0-3s: She stirs an iced latte and smiles at the camera. 3-7s: She says in warm conversational English: \"You are five minutes late, so coffee is on you.\" 7-10s: Soft laugh and natural phone camera sway. Audio: Cozy cafe ambience, ice clinking, clear natural female English voice.",
    "duration": 10,
    "aspect_ratio": "9:16",
    "images": [
      "https://r2.apimodels.app/assets/muse-cases/20261030-cafe-date/ref-head.jpg",
      "https://r2.apimodels.app/assets/muse-cases/20261030-cafe-date/ref-turn.jpg"
    ]
  }'
```

---

## 4. 収録されている 205 本のプロンプトカテゴリ

全 205 本のプロンプトは [`data/prompts.json`](data/prompts.json) と [`prompts/`](prompts) ディレクトリに収録されており、[GitHub Pages インタラクティブ検索＆コスト計算機](https://apimodels.github.io/muse-video-prompts/) または [apimodels.app オンラインギャラリー](https://apimodels.app/muse-video-prompts) で動画再生・ワンクリックコピーが可能です。

- **マルチショット・ビートカット（三面図リファレンス型）**（31本）
- **彼氏目線 POV（9:16 ワンカット＋セリフ）**（39本）
- **自撮り・スマホ Vlog（手ブレ・リアル肌質）**（28本）
- **ダンス・BPM同期**（14本） / **ファッションポートレート**（12本） / **衣装チェンジ・トランジション**（5本）
- **時代劇・歴史ファンタジー**（23本） / **アニメ・CG**（14本） / **ドキュメンタリー・風景**（9本） / **ASMR・シネマ・長尺脚本**（29本）

## ライセンスとクレジット

各プロンプトおよび元動画の著作権は各クリエイターに帰属します。当リポジトリ独自の解説・分類データ・検索UI・サンプルコードは [CC BY 4.0](LICENSE) で公開しています（引用時は [apimodels.app](https://apimodels.app) へのリンクを記載してください）。
