from app.services.llm.prompts import RAG_SYSTEM_V1, RAG_SYSTEM_V2, build_rag_user_message


def test_rag_user_message_wraps_sources_and_question() -> None:
    msg = build_rag_user_message("What is ATP?", [(1, "ATP stores energy."), (2, "Mitochondria.")])
    assert '<source id="1">' in msg
    assert '<source id="2">' in msg
    assert msg.rstrip().endswith("</question>")


def test_system_prompt_is_static() -> None:
    # Prompt caching needs a byte-stable system prompt: no format placeholders.
    assert "{" not in RAG_SYSTEM_V1


def test_v2_system_prompt_is_static() -> None:
    assert "{" not in RAG_SYSTEM_V2
