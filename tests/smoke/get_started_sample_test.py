"""Smoke tests for the first getting-started sample."""

from __future__ import annotations

import ast
import py_compile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_PATH = REPO_ROOT / "samples" / "01-get-started" / "01_hello_agent.py"


class HelloAgentSampleTests(unittest.TestCase):
    def test_sample_file_compiles(self) -> None:
        self.assertTrue(SAMPLE_PATH.is_file(), f"Missing sample: {SAMPLE_PATH}")

        py_compile.compile(str(SAMPLE_PATH), doraise=True)

    def test_sample_reads_foundry_configuration_from_environment(self) -> None:
        self.assertTrue(SAMPLE_PATH.is_file(), f"Missing sample: {SAMPLE_PATH}")

        tree = ast.parse(SAMPLE_PATH.read_text(encoding="utf-8"))
        constants = {
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
        }

        self.assertIn("FOUNDRY_OPENAI_BASE_URL", constants)
        self.assertIn("FOUNDRY_MODEL_DEPLOYMENT_NAME", constants)
        self.assertFalse(
            any(value.startswith("gpt-") for value in constants),
            "Do not commit a concrete model deployment name.",
        )
        self.assertFalse(
            any(value.startswith("https://") for value in constants),
            "Do not commit a concrete Foundry OpenAI base URL.",
        )

    def test_sample_has_async_main_entrypoint(self) -> None:
        self.assertTrue(SAMPLE_PATH.is_file(), f"Missing sample: {SAMPLE_PATH}")

        tree = ast.parse(SAMPLE_PATH.read_text(encoding="utf-8"))
        async_functions = {
            node.name for node in ast.walk(tree) if isinstance(node, ast.AsyncFunctionDef)
        }

        self.assertIn("main", async_functions)


if __name__ == "__main__":
    unittest.main()
