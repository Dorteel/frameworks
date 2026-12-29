import re


def after_wake(text):
    """Require the phrase at the start, then a word boundary."""
    match = re.match(r"^\s*hey[\s,]+atlas\b[\s,.:!?-]*(.*)$", text, re.I | re.S)
    return match[1].strip() if match else None
