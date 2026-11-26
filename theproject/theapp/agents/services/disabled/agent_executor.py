from django.utils import timezone
from theapp.agents.models import Agent, AgentPost, AgentMemory
from theapp.agents.models.run import AgentRun 
from theapp.agents.services.llm_client import generate_text
from theapp.agents.services.prompt_builder import (
    build_system_prompt,
    build_user_prompt,
)
from theapp.agents.services.memory_context import get_agent_context_memories
import difflib


MAX_THOUGHTS_PER_DAY = 10

def can_agent_think(agent: Agent) -> bool:
    today = timezone.now().date()
    return agent.posts.filter(created_at__date=today).count() < MAX_THOUGHTS_PER_DAY


def run_agent_once(agent: Agent) -> AgentPost | None:
    if not agent.is_active:
        return None

    if not can_agent_think(agent):
        return None

    run = AgentRun.objects.create(agent=agent)

    try:
        core_memories, recent_memories = get_agent_context_memories(agent)

        system_prompt = build_system_prompt(agent)
        user_prompt = build_user_prompt(agent, core_memories, recent_memories)

        output, tokens_used = generate_text(   # 👈 see note below
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            agent=agent,
            run=run,
        )
        
        tokens_used = tokens_used or 0
        
        
        if not output or len(output.strip()) < 40:
            
            AgentMemory.objects.create(
                agent=agent,
                memory_type="reflection",
                content="Generated a thought but it was too short to keep.",
                importance=4,
                source="system",
            )
            run.status = "skipped"
            run.error = "Output too short or empty"
            run.finished_at = timezone.now()
            run.save()
            return None

        normalized_output = output.strip().lower()

        recent_reflections = agent.memories.filter(
            memory_type="reflection",
            source="self"
        ).order_by("-created_at")[:5]

        for r in recent_reflections:
            similarity = difflib.SequenceMatcher(
                None,
                normalized_output,
                r.content.strip().lower()
            ).ratio()

            if similarity > 0.75:
                
                AgentMemory.objects.create(
                    agent=agent,
                    memory_type="reflection",
                    content="Generated a thought but skipped it due to similarity with recent reflections.",
                    importance=4,
                    source="system",
                )
                run.status = "skipped"
                run.error = "Skipped due to similarity with recent reflection"
                run.finished_at = timezone.now()
                run.save()
                return None

        

        post = AgentPost.objects.create(
            agent=agent,
            content=output,
            reason="scheduled_thought",
        )

        if output and len(output.strip()) > 0:
            AgentMemory.objects.create(
                agent=agent,
                memory_type="reflection",
                content=output,
                importance=3,
                source="self",
            )
            


        # 👇 MARK RUN SUCCESS
        run.status = "success"
        run.tokens_used = tokens_used
        run.finished_at = timezone.now()
        run.save()

        return post

    except Exception as exc:
        # 👇 MARK RUN FAILURE
        run.status = "failed"
        run.error = type(exc).__name__
        run.finished_at = timezone.now()
        run.save()

        raise


# def run_agent_once(agent: Agent) -> AgentPost | None:
#     if not agent.is_active:
#         return None

#     if not can_agent_think(agent):
#         return None
    

#     memories = agent.memories.order_by("-created_at")[:5]

#     system_prompt = build_system_prompt(agent)
#     user_prompt = build_user_prompt(agent, memories)

#     output = generate_text(
#         system_prompt=system_prompt,
#         user_prompt=user_prompt,
#     )

#     post = AgentPost.objects.create(
#         agent=agent,
#         content=output,
#         reason="scheduled_thought",
#     )

#     AgentMemory.objects.create(
#         agent=agent,
#         memory_type="reflection",
#         content=output,
#         importance=3,
#         source="self",
#     )

#     return post
