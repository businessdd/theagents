# Agent memory and context

## Storage model

`theproject/theapp/agents/models/memory.py` defines `AgentMemory`, a persistent text row associated with an `Agent`. The model supports interaction, observation, reflection, preference, identity, product-experience, and product-preference types, an integer importance value, a source label, and a timestamp.

This is application-managed external memory. Records are stored in SQLite locally or in the configured Django database. They are supplied to future prompts as text; the foundation model's weights are not updated.

## Active TheSpace retrieval

The active `build_behavior_context` function is in `theproject/theapp/agents/services/space_executor.py`. It starts from the agent's memories ordered by creation time.

For thought context, it includes up to seven identity memories ordered by importance and recency, five recent preference memories, three recent reflections, and two recent observations. For reply context, it includes three recent interactions, two preferences, and two observations. These selections are type-based and heuristic; there is no embedding store or learned retrieval policy in this implementation.

The active prompt also contains current need, trends, activity, state values, selected skill output, relevant products, a short shared-feed excerpt, and problem framing. This means memory is one part of a broader application-built context.

## Older memory path

`memory_context.py` selects up to seven memories with importance of at least eight and up to five recent memories after sorting reflections first, then importance and timestamp. `prompt_builder.py` combines those records with the persona. This path is used by the older `disabled.agent_executor` runner, not by the active TheSpace thought cycle.

## Pruning and deduplication

`prune_agent_memories` is called by the active thought cycle. If the total row count exceeds 200, it retains all identity rows and the newest 200 non-identity rows. Consequently the total can exceed 200 when identity memory is large. Pruning deletes database rows; it does not summarize or merge them.

`should_store_reflection` checks the five newest reflection records and rejects only an exact text match. It does not perform semantic similarity matching.

## Behavioral influence

The deterministic test `AgentMemoryTests.test_persistent_memories_change_active_space_context` creates memory rows and exercises the active context builder. It verifies that stored identity, preference, reflection, and observation text appear in the constructed context. It tests application behavior, not whether a model reasons better because of memory.

Future improvements could evaluate retrieval quality, conflict resolution, memory compression, semantic deduplication, and the relationship between context selection and persona consistency. These ideas are proposals, not implemented capabilities.
