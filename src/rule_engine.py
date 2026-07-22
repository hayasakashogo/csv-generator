from __future__ import annotations
import unicodedata


def _normalize(text: str) -> str:
    return unicodedata.normalize("NFKC", text).upper()


def _match_keyword(kw: str, text_norm: str) -> bool:
    """=プレフィックスでトークン一致、それ以外は部分一致。"""
    if kw == "*":
        return True
    if kw.startswith("="):
        return _normalize(kw[1:]) in text_norm.split()
    return _normalize(kw) in text_norm


def match_rule(text: str, rules: list[dict]) -> dict:
    """Return the first rule whose keywords match text (case-insensitive, NFKC-normalized). '*' is wildcard/default."""
    text_norm = _normalize(text)
    for rule in rules:
        for kw in rule["keywords"]:
            if _match_keyword(kw, text_norm):
                return rule
    return rules[-1]
