import os
import tomllib

from pathlib import Path
from dotenv import load_dotenv


# Project root is the parent of the harness directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_harness_config():
    """
    Load environment variables and harness configuration.
    """

    # Explicitly load .env from the project root.
    env_path = PROJECT_ROOT / ".env"

    if not env_path.exists():
        raise FileNotFoundError(
            f".env file not found at: {env_path}"
        )

    load_dotenv(dotenv_path=env_path, override=False)

    # Read the OpenAI API key.
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or not api_key.strip():
        raise ValueError(
            "OPENAI_API_KEY is missing. "
            "Check your project-root .env file."
        )

    # Load harness.toml.
    config_path = PROJECT_ROOT / "harness.toml"

    if not config_path.exists():
        raise FileNotFoundError(
            f"harness.toml not found at: {config_path}"
        )

    with open(config_path, "rb") as file:
        config = tomllib.load(file)

    # Validate required configuration sections.
    required_sections = [
        "agent",
        "runtime",
        "tools",
        "security"
    ]

    for section in required_sections:
        if section not in config:
            raise ValueError(
                f"Missing [{section}] section in harness.toml"
            )

    # Validate agent settings.
    agent_config = config["agent"]

    required_agent_keys = [
        "name",
        "model",
        "temperature",
        "max_iterations"
    ]

    for key in required_agent_keys:
        if key not in agent_config:
            raise ValueError(
                f"Missing agent configuration: {key}"
            )

    if not 0 <= agent_config["temperature"] <= 2:
        raise ValueError("Temperature must be between 0 and 2.")

    if agent_config["max_iterations"] < 1:
        raise ValueError("max_iterations must be at least 1.")

    if config["runtime"]["recursion_limit"] < 2:
        raise ValueError("recursion_limit must be at least 2.")

    if not isinstance(config["tools"]["allowed_tools"], list):
        raise ValueError("allowed_tools must be a TOML list.")

    # Pass the key explicitly to the application.
    config["api_key"] = api_key

    return config