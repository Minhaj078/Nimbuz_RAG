
import os
from dotenv import load_dotenv

# Load environment variables from project-root .env
load_dotenv()

# Primary provider
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()

# API keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Model names
GROQ_MODEL = os.getenv("GROQ_MODEL")
OPENAI_MODEL = os.getenv("OPENAI_MODEL")
GEMINI_MODEL = os.getenv("GEMINI_MODEL")

# Request settings
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "30"))
LLM_MAX_RETRIES = int(os.getenv("LLM_MAX_RETRIES", "1"))

# Supported providers
SUPPORTED_PROVIDERS = ["groq", "openai", "gemini"]


def validate_config():
    if LLM_PROVIDER not in SUPPORTED_PROVIDERS:
        raise ValueError(
            f"Unsupported LLM provider: {LLM_PROVIDER}"
        )

    if LLM_TIMEOUT <= 0:
        raise ValueError("LLM_TIMEOUT must be positive")

    if LLM_MAX_RETRIES < 0:
        raise ValueError("LLM_MAX_RETRIES cannot be negative")

    print("Configuration loaded successfully!")
    print(f"Primary provider: {LLM_PROVIDER}")
    print(f"Timeout: {LLM_TIMEOUT} seconds")
    print(f"Max retries: {LLM_MAX_RETRIES}")


if __name__ == "__main__":
    validate_config()
