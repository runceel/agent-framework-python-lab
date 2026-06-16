"""Minimal console agent using Microsoft Foundry Responses.

Set local values in `.env` before running this sample:

- FOUNDRY_OPENAI_BASE_URL
- FOUNDRY_MODEL_DEPLOYMENT_NAME
"""

from __future__ import annotations

import asyncio
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient
from azure.identity import AzureCliCredential
from dotenv import load_dotenv


FOUNDRY_OPENAI_BASE_URL = "FOUNDRY_OPENAI_BASE_URL"
FOUNDRY_MODEL_DEPLOYMENT_NAME = "FOUNDRY_MODEL_DEPLOYMENT_NAME"
DEFAULT_PROMPT = "In one short sentence, what can Microsoft Agent Framework help me build?"
REPO_ROOT = Path(__file__).resolve().parents[2]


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


def create_agent() -> Agent:
    """Create the console sample agent from local Microsoft Foundry configuration."""
    load_local_environment()
    openai_base_url = require_environment(FOUNDRY_OPENAI_BASE_URL)
    model_deployment_name = require_environment(FOUNDRY_MODEL_DEPLOYMENT_NAME)

    client = OpenAIChatClient(
        model=model_deployment_name,
        base_url=openai_base_url.rstrip("/"),
        credential=AzureCliCredential(),
    )
    return Agent(
        client=client,
        name="HelloConsoleAgent",
        instructions="You are a concise assistant for developers learning Microsoft Agent Framework.",
    )


def prompt_from_args(args: Sequence[str]) -> str:
    """Return the prompt passed on the command line, or a small default prompt."""
    prompt = " ".join(args).strip()
    return prompt or DEFAULT_PROMPT


async def main(args: Sequence[str] | None = None) -> None:
    """Run the console agent once and print the response."""
    prompt = prompt_from_args(sys.argv[1:] if args is None else args)
    agent = create_agent()

    print(f"User: {prompt}")
    result = await agent.run(prompt)
    print(f"Agent: {result}")


if __name__ == "__main__":
    asyncio.run(main())
