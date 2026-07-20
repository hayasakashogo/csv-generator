from __future__ import annotations


def match_rule(text: str, rules: list[dict]) -> dict:
    """Return the first rule whose keywords match text (case-insensitive). '*' is wildcard/default."""
    text_upper = text.upper()
    for rule in rules:
        for kw in rule["keywords"]:
            if kw == "*" or kw.upper() in text_upper:
                return rule
    return rules[-1]
