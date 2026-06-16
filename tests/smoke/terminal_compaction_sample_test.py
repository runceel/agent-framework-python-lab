"""Smoke tests for the terminal compaction sample."""

from __future__ import annotations

import ast
import importlib.util
import py_compile
import unittest
from pathlib import Path
from types import ModuleType

from agent_framework import EXCLUDED_KEY, Message


REPO_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_PATH = REPO_ROOT / "samples" / "02-terminal-compaction" / "terminal_compaction_chat.py"
README_PATH = REPO_ROOT / "samples" / "02-terminal-compaction" / "README.md"


def load_sample_module() -> ModuleType:
    """Load the terminal compaction sample as a module for focused behavior tests."""
    spec = importlib.util.spec_from_file_location("terminal_compaction_chat", SAMPLE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load sample module: {SAMPLE_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TerminalCompactionSampleTests(unittest.TestCase):
    def test_sample_file_compiles(self) -> None:
        self.assertTrue(SAMPLE_PATH.is_file(), f"Missing sample: {SAMPLE_PATH}")

        py_compile.compile(str(SAMPLE_PATH), doraise=True)

    def test_sample_uses_agent_framework_compaction_providers(self) -> None:
        self.assertTrue(SAMPLE_PATH.is_file(), f"Missing sample: {SAMPLE_PATH}")

        tree = ast.parse(SAMPLE_PATH.read_text(encoding="utf-8"))
        imported_names = {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module == "agent_framework"
            for alias in node.names
        }

        self.assertIn("CompactionProvider", imported_names)
        self.assertIn("InMemoryHistoryProvider", imported_names)
        self.assertIn("TruncationStrategy", imported_names)
        self.assertIn("SummarizationStrategy", imported_names)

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

    def test_sample_exposes_truncate_and_summarize_strategy_options(self) -> None:
        self.assertTrue(SAMPLE_PATH.is_file(), f"Missing sample: {SAMPLE_PATH}")

        tree = ast.parse(SAMPLE_PATH.read_text(encoding="utf-8"))
        constants = {
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
        }

        self.assertIn("--strategy", constants)
        self.assertIn("truncate", constants)
        self.assertIn("summarize", constants)

    def test_sample_compacts_after_current_turn_is_stored(self) -> None:
        self.assertTrue(SAMPLE_PATH.is_file(), f"Missing sample: {SAMPLE_PATH}")

        tree = ast.parse(SAMPLE_PATH.read_text(encoding="utf-8"))
        context_provider_lists = [
            keyword.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            for keyword in node.keywords
            if keyword.arg == "context_providers" and isinstance(keyword.value, ast.List)
        ]

        self.assertTrue(context_provider_lists, "Agent should configure context_providers.")
        provider_names = [
            element.id
            for element in context_provider_lists[0].elts
            if isinstance(element, ast.Name)
        ]
        self.assertEqual(
            ["compaction", "history"],
            provider_names,
            "History should persist the current turn before reverse-order after_run compaction runs.",
        )

    def test_history_snapshot_shows_compacted_messages_only(self) -> None:
        self.assertTrue(SAMPLE_PATH.is_file(), f"Missing sample: {SAMPLE_PATH}")
        sample = load_sample_module()
        summary = Message(role="assistant", contents=["Summary of older turns."])
        excluded = Message(role="user", contents=["Original older turn."])
        excluded.additional_properties[EXCLUDED_KEY] = True
        recent = Message(role="assistant", contents=["Recent answer."])

        visible_messages = sample.visible_history_messages([summary, excluded, recent])

        self.assertEqual([summary, recent], visible_messages)

    def test_history_snapshot_does_not_truncate_message_text(self) -> None:
        self.assertTrue(SAMPLE_PATH.is_file(), f"Missing sample: {SAMPLE_PATH}")
        sample = load_sample_module()
        long_text = "x" * 120

        rendered = sample.format_history_line(1, Message(role="assistant", contents=[long_text]))

        self.assertIn(long_text, rendered)

    def test_sample_readme_documents_both_strategies(self) -> None:
        self.assertTrue(README_PATH.is_file(), f"Missing sample README: {README_PATH}")

        readme = README_PATH.read_text(encoding="utf-8")
        self.assertIn("--strategy truncate", readme)
        self.assertIn("--strategy summarize", readme)
        self.assertIn("FOUNDRY_OPENAI_BASE_URL", readme)
        self.assertIn("FOUNDRY_MODEL_DEPLOYMENT_NAME", readme)
        self.assertIn("コンパクト化後の履歴", readme)


if __name__ == "__main__":
    unittest.main()
