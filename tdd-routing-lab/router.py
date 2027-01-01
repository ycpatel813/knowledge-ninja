def route(priority: str) -> str:
    normalized = priority.strip().casefold()
    if normalized == "urgent":
        return "on-call"
    if normalized == "normal":
        return "general"
    raise ValueError("Unknown priority")
