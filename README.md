# WordFlow English

WordFlowは、「自分の言いたいこと」をパズルにして組み立てる多言語学習アプリです。現在はStreamlit Cloudで動作するデモ版で、利用者から実際の反応を得ることを目的としています。

## デモ版で目指すこと

- スマートフォン、タブレット、PCで画面崩れなく使える
- 候補を選んだ直後の反応が速く、待ち時間が分かりやすい
- 英語だけでなく、現在対応する日本語・英語・中国語・韓国語の言語ペアで使える
- 失敗時にも画面や入力内容を失わず、再試行できる
- 利用者の目線で作り込みながら、Streamlit内で保守しやすい構造にする

認証、課金、組織管理、永続的な学習履歴、公開SaaS向けの運用は、現時点の対象外です。実装改善の優先順位は[Streamlitデモ版 改善提案](docs/IMPROVEMENT_PROPOSAL.md)にまとめています。

## 現在の主な機能

- 日本語、英語、中国語、韓国語の入力・学習言語選択
- テキスト入力または音声入力
- 自分の文章から作られるパズル
- 候補チャンクの選択と単語の手入力
- 現在の文のリアルタイム翻訳、ヒント、Undo
- 完了後のAIフィードバック
- 最大1,200文字の3行日記など、長い入力にも対応
- スマートフォン向けレスポンシブCSS
- 初回生成で候補と途中翻訳をまとめ、通常選択時は追加AI呼び出しなし
- `st.fragment`によるパズル領域だけの再実行
- PC・タブレット・スマートフォンに切り替わるレイアウト

## 使い方

1. 入力言語と学習言語を選びます。
2. 言いたいことを入力します。
3. 表示された候補から、学習言語の文になるように選択します。
4. 翻訳とヒントを確認しながら、Undoや手入力も使えます。
5. 完了するとAIからフィードバックを受け取れます。

## 構成

```text
.
├── app.py                       # Streamlitのエントリポイントと画面切り替え
├── responsive.py                # レスポンシブCSSとStreamlitレイアウト補助
├── requirements.txt             # Python依存関係
├── docs/
│   └── IMPROVEMENT_PROPOSAL.md  # Streamlitデモ版のUI・性能・構造改善案
└── src/
    ├── llm_engine.py            # Geminiへのリクエスト、翻訳、採点
    ├── state_manager.py         # セッション状態
    ├── distractor_manager.py    # 固定候補のフォールバック
    ├── language_utils.py        # 言語コード、音声、文章結合
    └── components/
        ├── goal_ui.py           # 言語選択と目標文入力
        ├── puzzle_ui.py         # パズル、Undo、ヒント、手入力、結果
        └── trans_ui.py          # 現在文の翻訳
```

パズル生成と状態更新の自動テストは`tests/`にあります。

```bash
python -m unittest discover -s tests -v
```

## ローカル実行

Python 3.11以降を推奨します。

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`.streamlit/secrets.toml`を作成し、Geminiの設定を追加します。

```toml
GEMINI_API_KEY = "your-api-key"
GEMINI_MODEL_NAME = "your-model-name"
```

`GEMINI_API_KEY`と`GEMINI_MODEL_NAME`は環境変数でも指定できます。APIキーはコミットしないでください。

起動:

```bash
streamlit run app.py
```

## Streamlitデモ版の現状制約

- 画面操作でStreamlitの再実行が発生する
- 初回の候補・途中翻訳生成は文章の長さに応じて時間がかかる
- セッション状態と画面描画・API処理が一部混在している
- Streamlit内部のDOM属性へ依存するCSSがあり、変更に弱い
- 自由入力で想定経路を外れた時は、文の再計算のためAI呼び出しが必要
- デモ中のログは本文を保存せず文字数などのメタデータだけ記録する

## 改善の順序

1. 利用者テストで360px、768px、1440pxの操作感と初回生成時間を確認する。
2. 誤答や手入力による再計算ルートの品質を改善する。
3. レスポンスとエラーの匿名メトリクスから改善対象を絞る。
4. 実際の利用パターンに合わせ、候補数、翻訳量、ヒント、採点表示を調整する。

詳細な設計と実装順序は[Streamlitデモ版 改善提案](docs/IMPROVEMENT_PROPOSAL.md)を参照してください。
