# Troubleshooting

## Missing environment variables

Check the sample README and module docstring for required variables after samples are added. Copy `.env.example` to `.env` and fill in only the values needed by that sample.

## Azure authentication failures

For Azure-backed samples, run `az login` and confirm the subscription has access to the Azure resources used by the sample.

## Import errors

Install the project dependencies from the repository root:

```powershell
python -m pip install -e .
```

If a sample declares PEP 723 metadata, run it with a compatible runner such as `uv run`.
