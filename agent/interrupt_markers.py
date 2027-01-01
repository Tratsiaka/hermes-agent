"""Status-string markers compared outside the turn machinery.

Kept in their own module: importing ``agent.conversation_loop`` pulls the whole
turn graph (turn_context -> compaction engine, ~7.5 s) just to compare a prefix.
``agent.conversation_loop`` re-exports this name.
"""

INTERRUPT_WAITING_FOR_MODEL_PREFIX = "Operation interrupted: waiting for model response ("
