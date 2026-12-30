"""Provider registry: the native runtimes this template supports."""

PROVIDERS = ("codex", "claude", "antigravity")


def require(name: object) -> str:
    """Return a registered provider id, or raise ValueError naming the problem."""
    if isinstance(name, str) and name in PROVIDERS:
        return name
    text = str(name).lower()
    if "gemini" in text:
        raise ValueError(
            f"{name!r} is not the Antigravity provider: Gemini CLI and model names "
            "are different runtimes; use 'antigravity'"
        )
    raise ValueError(f"unknown provider {name!r}; expected one of {PROVIDERS}")
