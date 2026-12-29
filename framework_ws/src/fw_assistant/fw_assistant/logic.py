"""Keep explicit notebook requests separate from optional conversational replies."""

import re


def route(text, chat):
    original = text.strip()
    text = original.rstrip(".!?").strip()
    if text.casefold() in ("hello", "hey", "hi", "help", "hello atlas"):
        return "reply", "I'm Atlas. Try asking where the spare pencil is, or say find map."
    match = re.fullmatch(
        r"(?:find|look up|search for|where (?:is|are)|where['’]s|where can i find)"
        r"\s+(?:(?:the|my|a)\s+)?(.+)", text, re.I)
    if match:
        return "lookup", match[1]
    return ("chat", original) if chat else ("lookup", text)


def messages(history, text):
    result = [{"role": "system", "content": (
        "You are Atlas, a concise spoken assistant on a Framework computer. "
        "Answer in a few plain sentences. You have no tools or system access.")}]
    for question, reply in history:
        result.extend([{"role": "user", "content": question},
                       {"role": "assistant", "content": reply}])
    return result + [{"role": "user", "content": text}]
