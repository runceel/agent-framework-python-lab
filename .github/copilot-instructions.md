# Copilot Instructions

This repository contains Python samples built with Microsoft Agent Framework: https://github.com/microsoft/agent-framework. Keep changes small, explicit, and easy to iterate on.

## General guidelines

- Prefer simple, readable Python over clever abstractions.
- Preserve existing behavior unless the task explicitly asks for a change.
- Use type hints for new public functions, classes, and methods.
- Keep examples and sample code runnable from a clean checkout.
- Do not commit secrets, credentials, local environment files, or generated cache files.

## Python conventions

- Follow the Python version and tooling declared by the repository. If no project configuration exists yet, avoid adding version-specific syntax unless it is required by the task.
- Add dependencies only when they are necessary. When adding one, declare it in the appropriate project file such as `pyproject.toml` or `requirements.txt`.
- Prefer standard library modules when they are sufficient.
- Keep functions focused and testable.
- Use explicit error handling; do not hide failures with broad `except` blocks or silent fallbacks.

## Tests and validation

- Add or update tests when changing behavior.
- Run the most relevant existing tests or checks after code changes.
- If no test framework exists yet, use targeted validation such as running the changed script or `python -m compileall` on affected Python files.

## Documentation

- Update `README.md` or nearby documentation when adding setup steps, commands, dependencies, or user-facing behavior.
- Keep documentation concise and practical.
