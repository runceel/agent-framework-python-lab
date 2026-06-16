# Setup

Create a virtual environment and install the repository dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

Copy the example environment file and fill in only local values needed by the sample you run:

```powershell
Copy-Item .env.example .env
```

For samples that use Microsoft Foundry, sign in with the Azure CLI:

```powershell
az login
```

The first console sample requires `FOUNDRY_OPENAI_BASE_URL` and `FOUNDRY_MODEL_DEPLOYMENT_NAME`.
