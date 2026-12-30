"""The ONLY module that talks to the Claude API. Everything else goes through here.

Why centralised: one place for model choice, effort, streaming, refusal handling,
fallbacks, logging and (later) prompt caching / cost tracking.
See docs/architecture/llm.md.
"""

from collections.abc import AsyncIterator
from functools import lru_cache

import anthropic
from anthropic.types.beta import BetaMessageParam

from app.core.config import get_settings
from app.core.logging import get_logger

log = get_logger(__name__)

# One conversation turn as the Messages API takes it. Re-exported so callers can build
# message lists without importing `anthropic` themselves (only this module may).
Message = BetaMessageParam

# Server-side refusal fallback: if the primary model declines on safety grounds,
# the API re-runs the request on a suitable fallback model inside the same call.
FALLBACK_BETA = "server-side-fallback-2026-07-01"


@lru_cache
def get_anthropic_client() -> anthropic.AsyncAnthropic:
    # Zero-arg client: resolves ANTHROPIC_API_KEY or an `ant auth login` profile.
    # The SDK already retries (max_retries=2), so no hand-written retry loop.
    return anthropic.AsyncAnthropic()


async def stream_text(
    *,
    system: str,
    messages: list[BetaMessageParam],
    max_tokens: int | None = None,
) -> AsyncIterator[str]:
    """Stream the model's text output token-by-token.

    Streaming is the default for anything user-facing: it avoids HTTP timeouts on
    long outputs and gives the UI immediate feedback.
    """
    settings = get_settings()
    client = get_anthropic_client()

    async with client.beta.messages.stream(
        model=settings.anthropic_model,
        max_tokens=max_tokens or settings.llm_max_tokens,
        system=system,
        messages=messages,
        thinking={"type": "adaptive"},
        output_config={"effort": settings.anthropic_effort},
        betas=[FALLBACK_BETA],
        fallbacks="default",
    ) as stream:
        async for text in stream.text_stream:
            yield text
        final = await stream.get_final_message()

    usage = final.usage
    log.info(
        "llm.completed",
        model=final.model,
        stop_reason=final.stop_reason,
        input_tokens=usage.input_tokens,
        output_tokens=usage.output_tokens,
        cache_read_tokens=getattr(usage, "cache_read_input_tokens", None),
    )
    if final.stop_reason == "refusal":
        log.warning("llm.refusal", stop_details=str(final.stop_details))
    elif final.stop_reason == "max_tokens":
        log.warning("llm.truncated", max_tokens=max_tokens or settings.llm_max_tokens)
