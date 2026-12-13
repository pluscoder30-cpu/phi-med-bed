# -*- coding: utf-8 -*-
"""The markdown renderer: the generic envelope + the per-kind body renderers.

A document module registers its body renderer with ``@register(kind)``; the
generic fallback flattens the body. The renderer never invents a number — it
renders what the document carries.
"""
from __future__ import annotations

from phibed.reports.templates import ascii_, footer, header

#: kind -> body renderer (registered by the document modules).
_BODY_RENDERERS = {}


def register(kind):
    """Register a document kind's body renderer."""
    def deco(fn):
        _BODY_RENDERERS[kind] = fn
        return fn
    return deco


def render_body_generic(doc) -> list:
    """The fallback body renderer (a document whose kind has no body renderer)."""
    return [ascii_(doc["body"])]


def render_markdown(doc) -> str:
    """The document's markdown: the header + the body + the declaration.

    Every line is ASCII-safe (the campaign's cp1252 discipline): the whole
    block is transliterated, so a document with phi-mathematics in its body
    still prints on ANY console, never a mojibake or a crash.
    """
    lines = [ascii_(ln) for ln in header(doc)]
    lines += [ascii_(ln) for ln in
              _BODY_RENDERERS.get(doc["kind"], render_body_generic)(doc)]
    lines += [ascii_(ln) for ln in footer(doc)]
    return "\n".join(lines) + "\n"


__all__ = ["register", "render_body_generic", "render_markdown"]
