"""build_messages: turning a saved chat into a valid Messages API conversation."""

from app.services.rag.pipeline import Turn, build_messages


def roles_and_text(history: list[Turn], current: str = "NOW") -> list[tuple[str, str]]:
    return [(m["role"], str(m["content"])) for m in build_messages(history, current)]


def test_no_history_is_just_the_new_question() -> None:
    assert roles_and_text([]) == [("user", "NOW")]


def test_normal_history_is_kept_in_order() -> None:
    history = [Turn("user", "Q1"), Turn("assistant", "A1")]
    assert roles_and_text(history) == [("user", "Q1"), ("assistant", "A1"), ("user", "NOW")]


def test_history_starting_with_an_answer_drops_it() -> None:
    # The memory window can start mid-conversation, on an answer.
    history = [Turn("assistant", "A0"), Turn("user", "Q1"), Turn("assistant", "A1")]
    assert roles_and_text(history)[0] == ("user", "Q1")


def test_a_failed_answer_merges_the_two_questions() -> None:
    # Q1's answer failed, so two user messages are in a row: they must be joined.
    history = [Turn("user", "Q1"), Turn("assistant", "A1"), Turn("user", "Q2 (no answer)")]
    assert roles_and_text(history) == [
        ("user", "Q1"),
        ("assistant", "A1"),
        ("user", "Q2 (no answer)\n\nNOW"),
    ]


def test_empty_messages_are_ignored() -> None:
    history = [Turn("user", "Q1"), Turn("assistant", "   ")]
    assert roles_and_text(history) == [("user", "Q1\n\nNOW")]


def test_roles_always_alternate_and_end_with_user() -> None:
    history = [
        Turn("assistant", "a"),
        Turn("assistant", "b"),
        Turn("user", "c"),
        Turn("user", "d"),
        Turn("assistant", "e"),
        Turn("assistant", "f"),
    ]
    roles = [r for r, _ in roles_and_text(history)]
    assert roles == ["user", "assistant", "user"]
