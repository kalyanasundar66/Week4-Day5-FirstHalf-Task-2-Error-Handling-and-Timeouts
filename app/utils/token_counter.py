
import os
import tiktoken


MAX_RESUME_TOKENS = int(
    os.getenv("MAX_RESUME_TOKENS", "10000")
)


def count_tokens(text: str) -> int:
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(
        encoding.encode(
            text,
            disallowed_special=(),
        )
    )


def validate_resume_token_limit(text: str) -> int:
    token_count = count_tokens(text)

    if token_count > MAX_RESUME_TOKENS:
        raise ValueError(
            f"Resume exceeds the maximum limit of "
            f"{MAX_RESUME_TOKENS} tokens. "
            f"Received {token_count} tokens."
        )

    return token_count
