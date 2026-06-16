# 02 - Terminal compaction chat

このサンプルは、Terminal で対話しながら、Microsoft Agent Framework が保存済みの会話履歴を設定したしきい値に応じてコンパクト化する様子を確認するためのものです。

組み込みのコンパクト化方式を 2 種類選べます。

- `--strategy truncate`: `TruncationStrategy` を使い、メッセージ数のしきい値を超えたら古い non-system メッセージグループを除外します。
- `--strategy summarize`: `SummarizationStrategy` を使い、直近のターンをそのまま残しつつ、古いメッセージグループを生成された要約に置き換えます。この方式では、要約が発火したタイミングで追加のモデル呼び出しが発生します。

## 前提条件

1. リポジトリルートで依存関係をインストールします。
2. `AzureCliCredential` で認証できるように Azure CLI でサインインします。
3. `.env.example` を `.env` にコピーし、ローカルの Microsoft Foundry 値を設定します。

```powershell
python -m pip install -e .
az login
Copy-Item .env.example .env
```

## 環境変数

`.env` に次の値を設定します。`.env` はコミットしないでください。

| 変数 | 説明 |
| --- | --- |
| `FOUNDRY_OPENAI_BASE_URL` | `/openai/v1` で終わる Microsoft Foundry の OpenAI-compatible base URL です。`/responses` は含めません。 |
| `FOUNDRY_MODEL_DEPLOYMENT_NAME` | サンプルから呼び出すモデルの deployment 名です。 |

## 実行

既定の切り詰めサンプルを実行します。

```powershell
python samples\02-terminal-compaction\terminal_compaction_chat.py --strategy truncate
```

要約サンプルを実行します。

```powershell
python samples\02-terminal-compaction\terminal_compaction_chat.py --strategy summarize
```

この既定値では、4 回の短い会話で 8 件の non-system メッセージが保存されると、`target_count + threshold` の 6 件を超えるため、4 ターン目の後に生成された要約が履歴スナップショットに表示されます。

短い会話でコンパクト化を確認できるように、既定値は小さめにしています。必要に応じて調整できます。

```powershell
python samples\02-terminal-compaction\terminal_compaction_chat.py --strategy truncate --max-history-messages 8 --compact-to-messages 4
python samples\02-terminal-compaction\terminal_compaction_chat.py --strategy summarize --summary-target-messages 4 --summary-threshold-messages 2
```

## Terminal コマンド

| コマンド | 説明 |
| --- | --- |
| `/history` | 次のターンに読み込まれるコンパクト化後の履歴を表示します。 |
| `/help` | 利用できる Terminal コマンドを表示します。 |
| `/quit` | チャットを終了します。 |

各ユーザーターンの後に、サンプルはコンパクト化後の履歴スナップショットを表示します。`truncate` では古いメッセージが表示対象から外れます。`summarize` では古いメッセージが生成された要約メッセージに置き換わります。
