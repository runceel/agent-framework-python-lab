# 01 - Hello console agent

This sample creates a minimal console agent with Microsoft Agent Framework and a Microsoft Foundry model deployment exposed through the Responses API.

## Prerequisites

1. Install the repository dependencies from the repository root.
2. Sign in with Azure CLI so `AzureCliCredential` can authenticate.
3. Copy `.env.example` to `.env` and set your local Microsoft Foundry values.

```powershell
python -m pip install -e .
az login
Copy-Item .env.example .env
```

## Environment variables

Set these values in `.env`; do not commit `.env`.

| Variable | Description |
| --- | --- |
| `FOUNDRY_OPENAI_BASE_URL` | Your Microsoft Foundry OpenAI-compatible base URL ending in `/openai/v1`. Do not include `/responses`. |
| `FOUNDRY_MODEL_DEPLOYMENT_NAME` | The deployment name for the model you want the sample to call. |

## Run

Run the sample with the default prompt:

```powershell
python samples\01-get-started\01_hello_agent.py
```

Or pass a prompt on the command line:

```powershell
python samples\01-get-started\01_hello_agent.py "Explain agents in one sentence."
```

Expected output:

```text
User: Explain agents in one sentence.
Agent: ...
```
