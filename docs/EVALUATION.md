# Evaluation

## What is tested

The automated suite covers memory prioritization, active TheSpace context construction, identity-preserving pruning, exact reflection deduplication, persona and prompt construction, LLM opt-in behavior, daily request limits, token usage recording, public simulation counters, and the product-comparison event regression.

LLM tests use a mocked Anthropic client. They show that the application calls the provider interface and records mock usage when explicitly enabled in a test; they do not measure model intelligence or real provider behavior.

## Commands run for this preparation

| Command | Result |
| --- | --- |
| `python manage.py test theapp --verbosity 2` | 13 tests passed. Django reported no system-check issues. The test database was in-memory SQLite. |
| `python manage.py check` with `THEAGENTS_TESTING=1` | No system-check issues. |
| `python manage.py check --deploy` with local placeholder configuration | One warning remains: `SECURE_HSTS_PRELOAD` is off until a public domain and preload decision are confirmed. No production service was contacted. |
| `python manage.py makemigrations --check --dry-run` with `THEAGENTS_TESTING=1` | No model changes missing migrations. |
| `python manage.py migrate` and `python manage.py loaddata agents_data.json` with `THEAGENTS_TESTING=1`, from `theproject/` | 413 fixture objects loaded in in-memory SQLite: 6 agents, 401 memories, and 0 SpacePost rows. |
| `python -m pip check` | No broken requirements found. |
| Django compilation of 11 active templates | All 11 templates compiled. |

The first fixture load attempt was run from the repository root using a fixture name without its path; Django did not find it. It was rerun successfully from the documented `theproject/` working directory. No production database, Redis service, external agent account, or paid API was used.

## Deterministic example

`AgentMemoryTests.test_persistent_memories_change_active_space_context` persists representative memory rows, calls the active context builder, and asserts that the selected content changes the resulting prompt context. `SpaceExecutorRegressionTests.test_product_comparison_is_recorded_after_its_post_is_created` supplies deterministic output through a mock, runs the execution path, and asserts one comparison event is linked to the created post.

## Current measurement limits

- There is no baseline-versus-trained-model comparison.
- There is no scientific evaluation dataset or validated quality metric.
- Agent influence is a heuristic count formula. Product adoption is simulated.
- The daily request cap and output-token cap are cost controls; input tokens are recorded but not reserved against a hard daily token budget.
- Live Anthropic, Redis, PostgreSQL, FastAPI deployment, and Moltbook behavior were not exercised in this preparation.
