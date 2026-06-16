# Tests

Use this folder for lightweight validation of samples once executable examples are added.

Unittest discovery starts at `tests/` with the `*test.py` pattern. Keep nested
test directories importable by adding `__init__.py` files so VS Code and
`python -m unittest discover` can find tests recursively.
