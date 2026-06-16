# 01 - Hello console agent

このサンプルは、Microsoft Agent Framework と Responses API で公開された Microsoft Foundry モデル deployment を使って、最小構成の console agent を作成します。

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

既定のプロンプトでサンプルを実行します。

```powershell
python samples\01-get-started\01_hello_agent.py
```

または、コマンドラインでプロンプトを渡します。

```powershell
python samples\01-get-started\01_hello_agent.py "Explain agents in one sentence."
```

出力例:

```text
User: Explain agents in one sentence.
Agent: ...
```
