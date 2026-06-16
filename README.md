# agent-framework-python-lab

Python samples and lab exercises for Microsoft Agent Framework.

## Repository layout

This repository is organized as a sample-first project. The `samples/` folder is intentionally empty until sample topics and structure are decided.

```text
.
|-- README.md
|-- .env.example
|-- pyproject.toml
|-- samples/
|-- docs/
|-- scripts/
`-- tests/
```

| Path | Purpose |
| --- | --- |
| `samples/` | Empty workspace for samples to be added after their topics are decided. |
| `docs/` | Setup and troubleshooting notes that apply across samples. |
| `scripts/` | Maintenance scripts for validating sample structure and syntax. |
| `tests/` | Lightweight smoke tests for sample behavior once examples are added. |

## Getting started

1. Create and activate a Python virtual environment.
2. Install the project dependencies.
3. Add sample-specific environment variables only after a sample requires them.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

For future Azure-backed samples, authenticate explicitly before running them:

```powershell
az login
```

## Sample conventions

- Decide the sample topics and folder structure before adding files under `samples/`.
- Put sample-only dependencies in PEP 723 inline script metadata when they are not shared by the repository.
- Prefer explicit authentication in Azure samples so setup is easy to understand.
- Keep secrets and local environment files out of source control.
