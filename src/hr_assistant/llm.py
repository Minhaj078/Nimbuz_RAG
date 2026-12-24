
import logging
import time

from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI

from src.hr_assistant import config


logger = logging.getLogger(__name__)


def create_model(provider):
    """Create a LangChain chat model for the selected provider."""

    if provider == "groq":
        return ChatGroq(
            model=config.GROQ_MODEL,
            api_key=config.GROQ_API_KEY,
            timeout=config.LLM_TIMEOUT,
            max_retries=0
        )

    if provider == "openai":
        return ChatOpenAI(
            model=config.OPENAI_MODEL,
            api_key=config.OPENAI_API_KEY,
            timeout=config.LLM_TIMEOUT,
            max_retries=0
        )

    if provider == "gemini":
        return ChatGoogleGenerativeAI(
            model=config.GEMINI_MODEL,
            google_api_key=config.GEMINI_API_KEY,
            timeout=config.LLM_TIMEOUT,
            max_retries=0
        )

    raise ValueError(f"Unsupported provider: {provider}")


def is_retryable(error):
    """Identify temporary provider failures."""

    status = getattr(error, "status_code", None)

    if status in (408, 429, 500, 502, 503, 504):
        return True

    if isinstance(error, (TimeoutError, ConnectionError)):
        return True

    return False


def generate_response(prompt):
    """Try the primary provider, then configured fallbacks."""

    providers = [
        config.LLM_PROVIDER,
        "groq",
        "gemini",
        "openai"
    ]

    # Remove duplicate providers while preserving order
    providers = list(dict.fromkeys(providers))

    for provider in providers:

        api_key = getattr(
            config, f"{provider.upper()}_API_KEY", None
        )
        model_name = getattr(
            config, f"{provider.upper()}_MODEL", None
        )

        if not api_key or not model_name:
            logger.warning("%s is not configured. Skipping.", provider)
            continue

        try:
            model = create_model(provider)

            start = time.time()
            response = model.invoke(prompt)
            latency = round(time.time() - start, 2)

            answer = response.content

            if not isinstance(answer, str) or not answer.strip():
                raise ValueError("Empty or non-text model response")

            logger.info(
                "Provider %s succeeded in %s seconds",
                provider, latency
            )

            return {
                "answer": answer,
                "provider": provider,
                "latency": latency,
                "usage": response.usage_metadata
            }

        except Exception as error:
            logger.warning(
                "%s failed with %s",
                provider, type(error).__name__
            )

            if not is_retryable(error):
                # Do not hide authentication or invalid request errors.
                raise

            logger.warning("Trying the next provider...")

    raise RuntimeError("All configured LLM providers failed.")

def stream_response(prompt):
    """Stream response chunks from the configured LLM provider."""

    providers = list(dict.fromkeys([
        config.LLM_PROVIDER,
        "groq",
        "gemini",
        "openai"
    ]))

    for provider in providers:
        api_key = getattr(config, f"{provider.upper()}_API_KEY", None)
        model_name = getattr(config, f"{provider.upper()}_MODEL", None)

        if not api_key or not model_name:
            continue

        try:
            model = create_model(provider)

            logger.info("Starting streaming with %s", provider)

            for chunk in model.stream(prompt):
                content = chunk.content

                if isinstance(content, str) and content:
                    yield content

            return

        except Exception as error:
            logger.warning(
                "%s streaming failed: %s",
                provider,
                type(error).__name__
            )

            if not is_retryable(error):
                raise

            logger.warning("Trying next provider for streaming...")

    raise RuntimeError("All configured LLM providers failed.")


if __name__ == "__main__":
    prompt = "Explain RAG in simple words."

    print("Streaming response:\n")

    for chunk in stream_response(prompt):
        print(chunk, end="", flush=True)

    print()

# if __name__ == "__main__":
#     result = generate_response(
#         "Explain an HR policy assistant in two simple sentences."
#     )

#     print("Provider:", result["provider"])
#     print("Response:", result["answer"])
#     print("Latency:", result["latency"])
