"""Interactive terminal chat that demonstrates Agent Framework compaction.

Set local values in `.env` before running this sample:

- FOUNDRY_OPENAI_BASE_URL
- FOUNDRY_MODEL_DEPLOYMENT_NAME
"""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Literal, cast

from agent_framework import (
    Agent,
    AgentSession,
    COMPACTION_STATE_KEY,
    EXCLUDED_KEY,
    GROUP_ANNOTATION_KEY,
    SUMMARY_OF_MESSAGE_IDS_KEY,
    CompactionProvider,
    CompactionStrategy,
    InMemoryHistoryProvider,
    Message,
    SummarizationStrategy,
    TruncationStrategy,
)
from agent_framework.openai import OpenAIChatClient
from azure.identity import AzureCliCredential
from dotenv import load_dotenv


FOUNDRY_OPENAI_BASE_URL = "FOUNDRY_OPENAI_BASE_URL"
FOUNDRY_MODEL_DEPLOYMENT_NAME = "FOUNDRY_MODEL_DEPLOYMENT_NAME"
DEFAULT_MAX_HISTORY_MESSAGES = 6
DEFAULT_COMPACT_TO_MESSAGES = 4
DEFAULT_SUMMARY_TARGET_MESSAGES = 4
DEFAULT_SUMMARY_THRESHOLD_MESSAGES = 2
REPO_ROOT = Path(__file__).resolve().parents[2]
StrategyName = Literal["truncate", "summarize"]


def load_local_environment() -> None:
    """Load repository-local `.env` values without requiring shell-specific setup."""
    load_dotenv(dotenv_path=REPO_ROOT / ".env")


def require_environment(name: str) -> str:
    """Return a required environment variable or raise a clear setup error."""
    value = os.getenv(name)
    if value is None or not value.strip():
        raise RuntimeError(
            f"Missing {name}. Copy .env.example to .env and set your local Microsoft Foundry value."
        )
    return value.strip()


def positive_int(value: str) -> int:
    """Parse a positive integer for argparse."""
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("value must be 1 or greater")
    return parsed


def non_negative_int(value: str) -> int:
    """Parse a non-negative integer for argparse."""
    parsed = int(value)
    if parsed < 0:
        raise argparse.ArgumentTypeError("value must be 0 or greater")
    return parsed


def parse_args(args: Sequence[str]) -> argparse.Namespace:
    """Parse terminal compaction sample options."""
    parser = argparse.ArgumentParser(
        description="Chat in a terminal and observe Agent Framework history compaction."
    )
    parser.add_argument(
        "--strategy",
        choices=("truncate", "summarize"),
        default="truncate",
        help="Compaction strategy to use after each turn.",
    )
    parser.add_argument(
        "--max-history-messages",
        type=positive_int,
        default=DEFAULT_MAX_HISTORY_MESSAGES,
        help="For truncate: compact when included non-system messages exceed this count.",
    )
    parser.add_argument(
        "--compact-to-messages",
        type=positive_int,
        default=DEFAULT_COMPACT_TO_MESSAGES,
        help="For truncate: keep this many included non-system messages after compaction.",
    )
    parser.add_argument(
        "--summary-target-messages",
        type=positive_int,
        default=DEFAULT_SUMMARY_TARGET_MESSAGES,
        help="For summarize: keep this many recent non-system messages verbatim.",
    )
    parser.add_argument(
        "--summary-threshold-messages",
        type=non_negative_int,
        default=DEFAULT_SUMMARY_THRESHOLD_MESSAGES,
        help="For summarize: trigger once target plus threshold is exceeded.",
    )
    parsed = parser.parse_args(args)
    if parsed.compact_to_messages > parsed.max_history_messages:
        parser.error("--compact-to-messages must be less than or equal to --max-history-messages")
    return parsed


def create_foundry_chat_client() -> OpenAIChatClient:
    """Create an OpenAI-compatible chat client from local Microsoft Foundry configuration."""
    openai_base_url = require_environment(FOUNDRY_OPENAI_BASE_URL)
    model_deployment_name = require_environment(FOUNDRY_MODEL_DEPLOYMENT_NAME)

    return OpenAIChatClient(
        model=model_deployment_name,
        base_url=openai_base_url.rstrip("/"),
        credential=AzureCliCredential(),
    )


def create_compaction_strategy(
    strategy_name: StrategyName,
    client: OpenAIChatClient,
    options: argparse.Namespace,
) -> CompactionStrategy:
    """Create the selected history compaction strategy."""
    if strategy_name == "truncate":
        return TruncationStrategy(
            max_n=options.max_history_messages,
            compact_to=options.compact_to_messages,
            preserve_system=True,
        )

    return SummarizationStrategy(
        client=client,
        target_count=options.summary_target_messages,
        threshold=options.summary_threshold_messages,
    )


def create_agent(options: argparse.Namespace) -> tuple[Agent, InMemoryHistoryProvider]:
    """Create the terminal sample agent and its in-memory history provider."""
    load_local_environment()
    client = create_foundry_chat_client()
    history = InMemoryHistoryProvider(skip_excluded=True)
    compaction = CompactionProvider(
        after_strategy=create_compaction_strategy(cast(StrategyName, options.strategy), client, options),
        history_source_id=history.source_id,
    )

    agent = Agent(
        client=client,
        name="TerminalCompactionAgent",
        instructions=(
            "You are a concise assistant for developers learning Microsoft Agent Framework. "
            "Remember important facts from the conversation when history is compacted."
        ),
        context_providers=[compaction, history],
    )
    return agent, history


def get_stored_messages(session: AgentSession, history_source_id: str) -> list[Message]:
    """Return messages stored by the history provider."""
    history_state = session.state.get(history_source_id, {})
    if not isinstance(history_state, dict):
        return []
    messages = history_state.get("messages", [])
    if not isinstance(messages, list):
        return []
    return cast("list[Message]", messages)


def text_for_message(message: Message) -> str:
    """Return compact text for a stored message."""
    return message.text or ", ".join(content.type for content in message.contents)


def is_summary_message(message: Message) -> bool:
    """Return whether a message is a generated compaction summary."""
    annotation = message.additional_properties.get(GROUP_ANNOTATION_KEY)
    return isinstance(annotation, dict) and bool(annotation.get(SUMMARY_OF_MESSAGE_IDS_KEY))


def visible_history_messages(messages: Sequence[Message]) -> list[Message]:
    """Return the compacted history that will be loaded into the next turn."""
    return [message for message in messages if not message.additional_properties.get(EXCLUDED_KEY, False)]


def format_history_line(index: int, message: Message) -> str:
    """Format one compacted history message without truncating message text."""
    marker = " summary" if is_summary_message(message) else ""
    text = text_for_message(message).replace("\n", " ")
    return f"  {index:02d}. [{message.role}]{marker} {text}"


def print_history_snapshot(session: AgentSession, history_source_id: str) -> None:
    """Print a small snapshot of persisted history and compaction metadata."""
    messages = get_stored_messages(session, history_source_id)
    if not messages:
        print("\nHistory: no stored messages yet.")
        return

    visible_messages = visible_history_messages(messages)
    excluded_count = sum(1 for message in messages if message.additional_properties.get(EXCLUDED_KEY, False))
    summary_count = sum(1 for message in messages if is_summary_message(message))
    compaction_state = session.state.get(COMPACTION_STATE_KEY, {})
    print(
        "\nCompacted history: "
        f"{len(visible_messages)} shown from {len(messages)} stored, "
        f"{excluded_count} excluded by compaction, {summary_count} generated summaries"
    )
    if isinstance(compaction_state, dict) and compaction_state:
        print(f"Compaction state: {', '.join(sorted(compaction_state))}")

    for index, message in enumerate(visible_messages, start=1):
        print(format_history_line(index, message))


def print_help() -> None:
    """Print terminal commands supported by the sample."""
    print("\nCommands:")
    print("  /history  Show the compacted history that will be loaded into the next turn.")
    print("  /help     Show this help.")
    print("  /quit     Exit the chat.")


async def run_terminal_chat(options: argparse.Namespace) -> None:
    """Run the terminal chat loop."""
    agent, history = create_agent(options)
    session = agent.create_session()
    turn = 0

    print("Terminal compaction chat")
    print(f"Strategy: {options.strategy}")
    print("Type a message and press Enter. Use /history, /help, or /quit.")

    while True:
        try:
            prompt = input("\nYou> ").strip()
        except EOFError:
            print()
            break

        if not prompt:
            continue
        if prompt in {"/quit", "/exit"}:
            break
        if prompt == "/help":
            print_help()
            continue
        if prompt == "/history":
            print_history_snapshot(session, history.source_id)
            continue

        turn += 1
        print(f"\nTurn {turn}")
        result = await agent.run(prompt, session=session)
        print(f"Agent: {result.text or result}")
        print_history_snapshot(session, history.source_id)

    print("Done.")


async def main(args: Sequence[str] | None = None) -> None:
    """Run the terminal compaction sample."""
    options = parse_args(sys.argv[1:] if args is None else args)
    await run_terminal_chat(options)


if __name__ == "__main__":
    asyncio.run(main())
