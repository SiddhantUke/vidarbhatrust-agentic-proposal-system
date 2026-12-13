"""Verify the live Groq connection with one small request."""

from llm.provider import ask_groq


def main() -> None:
    reply = ask_groq(
        system_prompt="You are a helpful assistant. Reply briefly.",
        user_prompt="Reply with exactly these words: GROQ CONNECTION READY",
    )
    print(f"Groq reply: {reply}")

    assert "GROQ" in reply.upper()


if __name__ == "__main__":
    main()