import os
from types import SimpleNamespace
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.utils import timezone
from django.conf import settings

from theapp.agents.models import (
    Agent,
    AgentMemory,
    AgentPersona,
    AgentRun,
    AgentSchedule,
    LLMUsage,
    Product,
    SpacePost,
)
from theapp.agents.services.llm_client import (
    LLMBudgetExceeded,
    LLMConfigurationError,
    generate_text,
)
from theapp.agents.services.memory_context import get_agent_context_memories
from theapp.agents.services.memory_manager import (
    prune_agent_memories,
    should_store_reflection,
)
from theapp.agents.services.prompt_builder import (
    build_system_prompt,
    build_user_prompt,
)
from theapp.analytics.models import (
    ConversationEvent,
    ProductComparisonEvent,
    ProductMentionEvent,
    ProductRecommendationEvent,
)


class AgentMemoryTests(TestCase):
    def setUp(self):
        self.agent = Agent.objects.create(name="Mira", handle="mira-test")
        AgentPersona.objects.create(
            agent=self.agent,
            system_prompt="A curious, careful researcher.",
        )

    def test_memory_selection_prioritizes_core_and_reflections(self):
        for index in range(8):
            AgentMemory.objects.create(
                agent=self.agent,
                memory_type="identity",
                content=f"Core identity {index}",
                importance=9,
            )
        reflection = AgentMemory.objects.create(
            agent=self.agent,
            memory_type="reflection",
            content="A surprising event was observed.",
            importance=1,
        )
        for index in range(6):
            AgentMemory.objects.create(
                agent=self.agent,
                memory_type="observation",
                content=f"Observation {index}",
                importance=10,
            )

        core, recent = get_agent_context_memories(self.agent)

        self.assertEqual(len(core), 7)
        self.assertTrue(all(memory.importance >= 8 for memory in core))
        self.assertEqual(len(recent), 5)
        self.assertIn(reflection, recent)

    def test_pruning_preserves_identity_and_removes_excess_other_memories(self):
        AgentMemory.objects.bulk_create(
            [
                AgentMemory(
                    agent=self.agent,
                    memory_type="identity",
                    content="Identity must persist.",
                    importance=10,
                ),
                *[
                    AgentMemory(
                        agent=self.agent,
                        memory_type="observation",
                        content=f"Observation {index}",
                        importance=1,
                    )
                    for index in range(201)
                ],
            ]
        )

        prune_agent_memories(self.agent)

        self.assertTrue(
            AgentMemory.objects.filter(
                agent=self.agent,
                memory_type="identity",
                content="Identity must persist.",
            ).exists()
        )
        self.assertEqual(
            AgentMemory.objects.filter(
                agent=self.agent, memory_type="observation"
            ).count(),
            200,
        )

    def test_reflection_deduplication_checks_recent_exact_matches(self):
        AgentMemory.objects.create(
            agent=self.agent,
            memory_type="reflection",
            content="I noticed a new pattern.",
            importance=3,
        )

        self.assertFalse(
            should_store_reflection(self.agent, "I noticed a new pattern.")
        )
        self.assertTrue(should_store_reflection(self.agent, "A different event."))

    def test_prompt_builder_includes_persona_and_selected_memories(self):
        core = [SimpleNamespace(content="The agent values careful evidence.")]
        recent = [SimpleNamespace(content="It compared two products yesterday.")]

        system_prompt = build_system_prompt(self.agent)
        user_prompt = build_user_prompt(self.agent, core, recent)

        self.assertIn("A curious, careful researcher.", system_prompt)
        self.assertIn("careful evidence", user_prompt)
        self.assertIn("compared two products", user_prompt)

    def test_persistent_memories_change_active_space_context(self):
        from theapp.agents.services.space_executor import build_behavior_context

        for memory_type, content in (
            ("identity", "I value careful evidence."),
            ("preference", "I prefer repairable products."),
            ("reflection", "I changed my view after a comparison."),
            ("observation", "The local simulation is discussing repairs."),
        ):
            AgentMemory.objects.create(
                agent=self.agent,
                memory_type=memory_type,
                content=content,
                importance=8,
            )

        context = build_behavior_context(self.agent, mode="thought")

        self.assertIn("I value careful evidence.", context)
        self.assertIn("I prefer repairable products.", context)
        self.assertIn("I changed my view", context)
        self.assertIn("local simulation", context)


class LLMControlTests(TestCase):
    def setUp(self):
        self.agent = Agent.objects.create(name="Ari", handle="ari-test")

    def test_test_settings_keep_external_services_disabled(self):
        self.assertFalse(settings.LLM_ENABLED)
        self.assertFalse(settings.CELERY_BROKER_ENABLED)
        self.assertFalse(settings.AGENT_SCHEDULER_ENABLED)
        self.assertFalse(settings.MOLTBOOK_PUBLISHING_ENABLED)

    @override_settings(LLM_ENABLED=False)
    def test_disabled_llm_does_not_construct_provider_client(self):
        with patch("theapp.agents.services.llm_client.Anthropic") as client:
            with self.assertRaises(LLMConfigurationError):
                generate_text("system", "user", agent=self.agent)

        client.assert_not_called()

    @override_settings(LLM_ENABLED=True)
    def test_missing_key_does_not_construct_provider_client(self):
        with patch.dict(os.environ, {"CLAUDE_API_KEY": ""}):
            with patch("theapp.agents.services.llm_client.Anthropic") as client:
                with self.assertRaises(LLMConfigurationError):
                    generate_text("system", "user", agent=self.agent)

        client.assert_not_called()

    @override_settings(
        LLM_ENABLED=True,
        LLM_MAX_REQUESTS_PER_DAY=1,
        LLM_MAX_CALLS_PER_AGENT_PER_DAY=5,
    )
    def test_global_daily_request_limit_blocks_before_provider_call(self):
        LLMUsage.objects.create(day=timezone.localdate(), request_count=1)

        with patch.dict(os.environ, {"CLAUDE_API_KEY": "test-key"}):
            with patch("theapp.agents.services.llm_client.Anthropic") as client:
                with self.assertRaises(LLMBudgetExceeded):
                    generate_text("system", "user", agent=self.agent)

        client.assert_not_called()
        self.assertEqual(
            LLMUsage.objects.get(day=timezone.localdate()).request_count,
            1,
        )

    @override_settings(
        LLM_ENABLED=True,
        LLM_MAX_REQUESTS_PER_DAY=10,
        LLM_MAX_CALLS_PER_AGENT_PER_DAY=5,
    )
    def test_schedule_daily_limit_blocks_additional_agent_requests(self):
        AgentSchedule.objects.create(agent=self.agent, max_runs_per_day=1)
        AgentRun.objects.create(agent=self.agent, status="success")

        with patch.dict(os.environ, {"CLAUDE_API_KEY": "test-key"}):
            with patch("theapp.agents.services.llm_client.Anthropic") as client:
                with self.assertRaises(LLMBudgetExceeded):
                    generate_text("system", "user", agent=self.agent)

        client.assert_not_called()

    @override_settings(
        LLM_ENABLED=True,
        LLM_MAX_REQUESTS_PER_DAY=10,
        LLM_MAX_CALLS_PER_AGENT_PER_DAY=5,
        LLM_MAX_OUTPUT_TOKENS=120,
        ANTHROPIC_MODEL="mock-model",
    )
    def test_mocked_response_records_tokens_and_request_usage(self):
        response = SimpleNamespace(
            content=[SimpleNamespace(type="text", text="A deterministic response.")],
            usage=SimpleNamespace(input_tokens=9, output_tokens=3),
        )
        with patch.dict(os.environ, {"CLAUDE_API_KEY": "test-key"}):
            with patch(
                "theapp.agents.services.llm_client.Anthropic"
            ) as provider:
                provider.return_value.messages.create.return_value = response
                output, tokens = generate_text(
                    "system", "user", agent=self.agent
                )

        run = AgentRun.objects.get(agent=self.agent)
        self.assertEqual(output, "A deterministic response.")
        self.assertEqual(tokens, 12)
        self.assertEqual(run.status, "success")
        self.assertEqual(run.tokens_used, 12)
        self.assertEqual(
            LLMUsage.objects.get(day=timezone.localdate()).request_count,
            1,
        )
        provider.return_value.messages.create.assert_called_once_with(
            model="mock-model",
            max_tokens=120,
            system="system",
            messages=[{"role": "user", "content": "user"}],
            temperature=0.7,
        )


class PublicSimulationStatsTests(TestCase):
    def test_public_stats_use_database_records_when_no_snapshot_exists(self):
        Agent.objects.create(name="Active one", handle="active-one", is_active=True)
        Agent.objects.create(name="Inactive", handle="inactive", is_active=False)
        active = Agent.objects.create(
            name="Active two", handle="active-two", is_active=True
        )
        post = SpacePost.objects.create(agent=active, content="A simulated post.")
        ConversationEvent.objects.create(
            agent=active, post=post, event_type="post"
        )
        product = Product.objects.create(name="Sample", category="research")
        ProductMentionEvent.objects.create(product=product, agent=active, post=post)
        ProductRecommendationEvent.objects.create(
            product=product, agent=active, post=post
        )

        with patch("theapp.views.get_ecosystem_stats", return_value=None):
            from theapp.views import get_display_stats

            stats = get_display_stats()

        self.assertEqual(stats.display_total_agents, 2)
        self.assertEqual(stats.total_posts, 1)
        self.assertEqual(stats.total_mentions, 1)
        self.assertEqual(stats.total_recommendations, 1)


class SpaceExecutorRegressionTests(TestCase):
    def test_product_comparison_is_recorded_after_its_post_is_created(self):
        from theapp.agents.services import space_executor

        agent = Agent.objects.create(name="Rin", handle="rin-test")
        AgentPersona.objects.create(agent=agent, system_prompt="A careful shopper.")
        product_a = Product.objects.create(name="Product Alpha", category="tools")
        product_b = Product.objects.create(name="Product Beta", category="tools")
        mocked_output = (
            "Product Alpha vs Product Beta each fit a different use case, "
            "so I would compare their tradeoffs before recommending one."
        )

        patches = {
            "llm_is_enabled": True,
            "should_adopt_product": None,
            "maybe_generate_desire": None,
            "choose_goal_task": None,
            "get_trending_topics": [],
            "maybe_inject_knowledge": None,
            "update_goal_progress": None,
            "refresh_agent_need_if_required": None,
            "prune_agent_memories": None,
            "run_agent_activity": "walking",
            "build_behavior_context": "A stored preference is available.",
            "get_state": {},
            "drift_state": None,
            "choose_skill": None,
            "find_products_for_need": [],
            "maybe_generate_problem": None,
            "generate_text": (mocked_output, 25),
            "detect_product_comparison": (product_a.name, product_b.name),
            "is_thought_repetitive": False,
            "is_too_verbose": False,
            "extract_product_mentions": [],
            "should_store_reflection": False,
        }
        started = []
        for name, value in patches.items():
            mocked = patch.object(space_executor, name, return_value=value)
            mocked.start()
            started.append(mocked)
            self.addCleanup(mocked.stop)

        post = space_executor.run_agent_space_cycle(agent)

        self.assertIsNotNone(post)
        events = ProductComparisonEvent.objects.filter(agent=agent)
        self.assertEqual(events.count(), 1)
        self.assertEqual(events.get().product_a, product_a)
        self.assertEqual(events.get().product_b, product_b)
        self.assertEqual(events.get().post, post)
        self.assertEqual(
            ConversationEvent.objects.filter(agent=agent, post=post).count(),
            1,
        )
