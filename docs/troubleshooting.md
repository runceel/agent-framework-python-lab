# Troubleshooting

## Missing environment variables

Check the sample README and module docstring for required variables. Copy `.env.example` to `.env` and fill in only the values needed by that sample.

## Microsoft Foundry authentication failures

For Microsoft Foundry samples, run `az login` and confirm the signed-in account has access to the Foundry resource and model deployment used by the sample.

## Microsoft Foundry base URL shape

The first console sample expects `FOUNDRY_OPENAI_BASE_URL` to end in `/openai/v1`. Do not include `/responses`. Keep the concrete base URL in `.env`; do not hardcode it in the sample.

## Import errors

Install the project dependencies from the repository root:

```powershell
python -m pip install -e .
```

If a sample declares PEP 723 metadata, run it with a compatible runner such as `uv run`.
