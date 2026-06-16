# Setup

Create a virtual environment and install the repository dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

For future samples that use Azure services, sign in with the Azure CLI:

```powershell
az login
```

Copy `.env.example` to `.env` only after a sample requires environment variables.
