"""Cheap progress predicate shared by the turn context and the gateway.

Kept out of ``agent.turn_context`` (its import graph is several seconds) so
gateway/run.py can use it without pulling the turn machinery.
``agent.turn_context`` re-exports this name.
"""


def compression_made_progress(
    orig_len: int, new_len: int, orig_tokens: int, new_tokens: int
) -> bool:
    """``True`` if a compression pass materially reduced the request: fewer rows, or a
    >5% token cut with the same rows (same floor as the overflow-handler retry).

    Compression can succeed by summarising message contents — reducing the estimated request token count —
    without reducing the message row count. Treating row count as the sole progress signal false-positives
    on size-only wins and surfaces a misleading "Cannot compress further" failure even when post-compression
    tokens are well below the model context window. See issue #39548 for an observed case: 220 → 220
    messages, ~288k → ~183k tokens on a 1M-context model still triggered auto-reset.
    The token reduction must be *material* (>5%) to count as progress — the same floor the overflow-handler
    retry path uses (conversation_loop.py, 39550) — so a sub-5% wobble doesn't keep the multi-pass loop
    spinning. See #39550.
    """
    return new_len < orig_len or (orig_tokens > 0 and new_tokens < orig_tokens * 0.95)
