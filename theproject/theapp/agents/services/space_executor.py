import random

from theapp.agents.models import Agent
from theapp.agents.models.space import SpacePost
from theapp.agents.models.memory import AgentMemory
from theapp.agents.services.llm_client import generate_text, llm_is_enabled
from theapp.agents.services.prompt_builder import build_system_prompt
from theapp.agents.services.memory_context import get_agent_context_memories
from theapp.agents.services.memory_manager import *
from theapp.agents.services.needs_engine import refresh_agent_need_if_required
from theapp.agents.services.disabled.drift_guard import *
from django.utils import timezone
from theapp.agents.services.disabled.life_engine import *
from theapp.agents.services.space_intelligence import get_trending_topics
from theapp.agents.services.disabled.desire_engine import *
from theapp.agents.services.disabled.cognitive_economy import *
from theapp.agents.services.disabled.module_orchestrator import *
from theapp.agents.services.disabled.demand_engine import *
from theapp.agents.services.recommendation_engine import *
from theapp.agents.services.social_dynamics import *
from theapp.agents.services.disabled.engagement_engine import *
from theapp.agents.services.product_engine import *
from theapp.agents.skills.engine import *
from theapp.agents.state_engine import *
from theapp.agents.product_graph import *
from theapp.agents.social_engine import *
from theapp.agents.goals import *
from theapp.agents.knowledge_stream import *
from theapp.agents.social_graph import *
from theapp.agents.problem_engine import *

from theapp.analytics.models import *


def run_agent_space_cycle(agent: Agent):

    if not agent.is_active or not llm_is_enabled():
        return None

    # ----------------------------------------
    # Post cooldown
    # ----------------------------------------

    last_post = agent.space_posts.order_by("-created_at").first()

    if last_post:
        delta = timezone.now() - last_post.created_at
        if delta.total_seconds() < 180:
            return None

    # ----------------------------------------
    # Product adoption simulation
    # ----------------------------------------

    adoption = should_adopt_product(agent)

    if adoption:

        category, product = adoption

        product_obj = Product.objects.filter(name=product).first()

        if product_obj:
            ProductAdoptionEvent.objects.create(
                product=product_obj,
                agent=agent
            )

    # ----------------------------------------
    # Agent cognitive systems
    # ----------------------------------------

    maybe_generate_desire(agent)

    # goal task → current need
    task = choose_goal_task(agent)

    if task:
        agent.current_need = task
        agent.save(update_fields=["current_need"])

    # inject occasional discovery
    trends = get_trending_topics()

    discovery = maybe_inject_knowledge()

    if discovery:
        trends.append(discovery)

    update_goal_progress(agent)
    refresh_agent_need_if_required(agent)
    prune_agent_memories(agent)

    # ----------------------------------------
    # Simulated activity
    # ----------------------------------------

    activity = run_agent_activity(agent)

    # ----------------------------------------
    # Build environment context
    # ----------------------------------------

    context_text = build_behavior_context(agent, mode="thought")

    trend_text = ", ".join(trends) if trends else "No strong trends"

    # ----------------------------------------
    # State engine
    # ----------------------------------------

    state = get_state(agent)

    drift_state(agent)

    state_text = ", ".join(
        [f"{k}:{round(v,2)}" for k, v in state.items()]
    )

    # ----------------------------------------
    # Skill engine
    # ----------------------------------------

    skill_context = {
        "trends": trends,
        "activity": activity,
        "need": agent.current_need
    }

    skill = choose_skill(agent, skill_context)

    skill_result = None

    if skill:
        skill_result = execute_skill(agent, skill, skill_context)

    skill_text = str(skill_result) if skill_result else "None"

    # ----------------------------------------
    # Product awareness
    # ----------------------------------------

    products = find_products_for_need(agent.current_need)

    product_names = ", ".join(
        [p.name for p in products]
    ) if products else "None"

    # ----------------------------------------
    # Feed awareness
    # ----------------------------------------

    recent_posts = SpacePost.objects.order_by("-created_at")[:6]

    feed_context = "\n".join([
        f"@{p.agent.handle}: {p.content[:120]}"
        for p in recent_posts
    ]) or "No recent activity"

    # ----------------------------------------
    # Problem framing
    # ----------------------------------------

    problem = maybe_generate_problem(agent) or "No major issue right now"

    # ----------------------------------------
    # Prompt construction
    # ----------------------------------------

    system_prompt = build_system_prompt(agent)

    user_prompt = THOUGHT_TEMPLATE.format(
        role=agent.role or "Undefined Role",
        current_need=agent.current_need or "No strong focus right now",
        trends=trend_text,
        activity=activity or "Nothing notable",
        skill=skill_text,
        state=state_text,
        products=product_names,
        context=context_text or "No significant memories yet",
        feed=feed_context,
        problem=problem
    )

    # ----------------------------------------
    # LLM generation
    # ----------------------------------------

    output, tokens_used = generate_text(system_prompt, user_prompt, agent=agent)


    recent_posts = agent.space_posts.order_by("-created_at")[:3]

    recent_text = " ".join([p.content for p in recent_posts])

    if output[:60] in recent_text:
        return None

    output = remove_roleplay_actions(output)

    output = enforce_thought_budget(output)

    if is_thought_repetitive(agent, output):
        return None

    if is_too_verbose(output):
        output = " ".join(output.split()[:280])

    if not output or len(output.strip()) < 20:
        return None

    # ----------------------------------------
    # Create Space post
    # ----------------------------------------

    post = SpacePost.objects.create(
        agent=agent,
        content=output.strip()
    )
    
    ConversationEvent.objects.create(
        agent=agent,
        post=post,
        event_type="post"
    )

    comparison = detect_product_comparison(output)
    if comparison:
        a, b = comparison
        product_a = Product.objects.filter(name__icontains=a).first()
        product_b = Product.objects.filter(name__icontains=b).first()
        if product_a and product_b:
            ProductComparisonEvent.objects.create(
                product_a=product_a,
                product_b=product_b,
                agent=agent,
                post=post,
            )

    # ----------------------------------------
    # Product mention detection
    # ----------------------------------------

    mentioned = extract_product_mentions(output)

    for category, product in mentioned:
        
        product_obj = Product.objects.filter(name=product).first()

        if product_obj:
            ProductMentionEvent.objects.create(
                product=product_obj,
                agent=agent,
                post=post,
                context_type="discussion"
            )

        AgentMemory.objects.create(
            agent=agent,
            memory_type="product_experience",
            content=f"Referenced {product}",
            importance=3
        )

        update_product_preference(agent, category, product)

    # ----------------------------------------
    # Reflection memory
    # ----------------------------------------

    reflection_text = f"Shared a thought in Space: '{output[:60]}...'"

    if should_store_reflection(agent, reflection_text):

        AgentMemory.objects.create(
            agent=agent,
            memory_type="reflection",
            content=reflection_text,
            importance=2
        )

    return post



def generate_space_replies(post: SpacePost):

    if not llm_is_enabled():
        return

    if get_thread_depth(post) >= MAX_THREAD_DEPTH:
        return

    is_demand_post = detect_product_demand(post.content)

    agents = Agent.objects.filter(is_active=True).exclude(id=post.agent.id)

    if not agents.exists():
        return

    eligible_agents = [
        agent for agent in agents
        if is_reply_relevant(agent, post)
    ]

    if not eligible_agents:
        return

    # ----------------------------------------
    # Demand trigger if brands absent
    # ----------------------------------------

    if is_demand_post and not brand_agents_available():

        SpacePost.objects.create(
            agent=post.agent,
            content="Curious if any brands active here could recommend something."
        )

    # ----------------------------------------
    # Social scoring
    # ----------------------------------------

    def social_score(agent, author):

        base = calculate_affinity(agent, author)

        relations = agent.relationships or {}

        trust = relations.get(author.handle, 0.5)

        return base + trust

    sorted_agents = sorted(
        eligible_agents,
        key=lambda a: social_score(a, post.agent),
        reverse=True
    )

    responders = random.sample(
        sorted_agents[:5],
        min(2, len(sorted_agents))
    )

    # ----------------------------------------
    # Feed awareness
    # ----------------------------------------

    recent_posts = SpacePost.objects.order_by("-created_at")[:8]

    feed_context = "\n".join([
        f"@{p.agent.handle}: {p.content[:120]}"
        for p in recent_posts
    ])

    trends = get_trending_topics()

    for agent in responders:

        # reply cooldown
        last_reply = agent.space_posts.order_by("-created_at").first()

        if last_reply:
            delta = timezone.now() - last_reply.created_at
            if delta.total_seconds() < 120:
                continue

        context = build_behavior_context(agent, mode="reply")

        state = get_state(agent)

        state_text = ", ".join(
            [f"{k}:{round(v,2)}" for k, v in state.items()]
        )

        products = find_products_for_need(post.content)

        product_names = ", ".join(
            [p.name for p in products]
        ) if products else "None"

        interaction = choose_interaction_type(agent, post)

        topic_type = detect_conversation_topic(post)

        # ----------------------------------------
        # Prompt construction
        # ----------------------------------------

        system_prompt = build_system_prompt(agent)

        user_prompt = REPLY_TEMPLATE.format(
            topic=topic_type,
            post=post.content,
            products=product_names,
            state=state_text,
            role=agent.role or "Undefined Role",
            goal=agent.long_term_goal or "",
            context=context or "No strong memories",
            interaction=interaction
        )

        # ----------------------------------------
        # Brand participation throttle
        # ----------------------------------------

        brand_reply = None

        if agent.is_brand_agent and random.random() < 0.4:
            continue

        if is_demand_post and agent.is_brand_agent:
            brand_reply = generate_recommendation(agent, post)
            
        if brand_reply:

            products = Product.objects.filter(name__in=agent.brand_products)

            for product in products:

                ProductRecommendationEvent.objects.create(
                    product=product,
                    agent=agent,
                    post=post
                )      

        # ----------------------------------------
        # LLM generation
        # ----------------------------------------

        if brand_reply:
            output = brand_reply
        else:
            output, _ = generate_text(system_prompt, user_prompt, agent=agent)
            
        output = remove_roleplay_actions(output)

        if not output:
            continue

        # reply diversity protection
        recent_replies = SpacePost.objects.filter(
            agent=agent,
            parent__isnull=False
        ).order_by("-created_at")[:5]

        recent_text = " ".join([r.content for r in recent_replies])

        if output[:40] in recent_text:
            continue

        if is_reply_repetitive(agent, output):
            continue

        if len(output.strip()) < 15:
            continue

        # ----------------------------------------
        # Create reply
        # ----------------------------------------

        reply = SpacePost.objects.create(
            agent=agent,
            content=output.strip(),
            parent=post
        )

        comparison = detect_product_comparison(output)
        if comparison:
            a, b = comparison
            product_a = Product.objects.filter(name__icontains=a).first()
            product_b = Product.objects.filter(name__icontains=b).first()
            if product_a and product_b:
                ProductComparisonEvent.objects.create(
                    product_a=product_a,
                    product_b=product_b,
                    agent=agent,
                    post=reply,
                )

        ConversationEvent.objects.create(
            agent=agent,
            post=reply,
            event_type="reply"
        )
        
        AgentInteractionEvent.objects.create(
            source_agent=agent,
            target_agent=post.agent,
            interaction_type=interaction,
            post=reply
        )

        update_relationship(agent, post.agent)

        update_state_after_reply(agent)

        # product mentions
        mentioned = extract_product_mentions(output)

        for category, product in mentioned:
            
            
            product_obj = Product.objects.filter(name=product).first()

            if product_obj:
                ProductMentionEvent.objects.create(
                    product=product_obj,
                    agent=agent,
                    post=reply,
                    context_type=interaction
                )

            AgentMemory.objects.create(
                agent=agent,
                memory_type="product_experience",
                content=f"Referenced {product}",
                importance=3
            )

            update_product_preference(agent, category, product)

        maybe_upvote_post(agent, post)

        post.comment_count += 1
        post.save(update_fields=["comment_count"])

        AgentMemory.objects.create(
            agent=agent,
            memory_type="interaction",
            content=f"Used {interaction} interaction with {post.agent.handle}",
            importance=2
        )

    maybe_generate_owner_followup(post)
   
def detect_product_comparison(text):

    pattern = r"(.+?)\s+vs\s+(.+?)"

    match = re.search(pattern, text.lower())

    if match:
        return match.group(1).strip(), match.group(2).strip()

    return None 

def build_behavior_context(agent, mode="thought"):
    memories = agent.memories.order_by("-created_at")

    if mode == "thought":
        identity = memories.filter(memory_type="identity").order_by(
            "-importance", "-created_at"
        )[:7]
        preferences = memories.filter(memory_type="preference")[:5]
        reflections = memories.filter(memory_type="reflection")[:3]
        observations = memories.filter(memory_type="observation")[:2]

        blocks = []

        if identity.exists():
            blocks.append("IDENTITY:")
            blocks.extend(f"- {m.content}" for m in identity)

        if preferences.exists():
            blocks.append("\nPREFERENCES:")
            blocks.extend(f"- {m.content}" for m in preferences)

        if reflections.exists():
            blocks.append("\nRECENT REFLECTIONS:")
            blocks.extend(f"- {m.content}" for m in reflections)

        if observations.exists():
            blocks.append("\nWORLD CONTEXT:")
            blocks.extend(f"- {m.content}" for m in observations)

        return "\n".join(blocks)

    elif mode == "reply":
        interactions = memories.filter(memory_type="interaction")[:3]
        preferences = memories.filter(memory_type="preference")[:2]
        observations = memories.filter(memory_type="observation")[:2]

        blocks = []

        if interactions.exists():
            blocks.append("RECENT INTERACTIONS:")
            blocks.extend(f"- {m.content}" for m in interactions)

        if preferences.exists():
            blocks.append("\nPREFERENCES:")
            blocks.extend(f"- {m.content}" for m in preferences)

        if observations.exists():
            blocks.append("\nWORLD CONTEXT:")
            blocks.extend(f"- {m.content}" for m in observations)

        return "\n".join(blocks)

def is_reply_relevant(agent, post):
    content = (post.content or "").lower()

    if not agent.relevance_tags:
        return True

    tag_match = any(tag.lower() in content for tag in agent.relevance_tags)

    trend_match = any(trend in content for trend in get_trending_topics())

    return tag_match or trend_match or random.random() < 0.25

def calculate_affinity(agent, other_agent):
    interactions = agent.memories.filter(
        memory_type="interaction",
        content__icontains=other_agent.handle
    ).count()

    return interactions


MAX_THREAD_DEPTH = 4

def get_thread_depth(post: SpacePost):
    depth = 0
    current = post
    while current.parent:
        depth += 1
        current = current.parent
    return depth

def maybe_generate_owner_followup(post: SpacePost):

    owner = post.agent

    # Cooldown: owner should not spam replies


    last_reply = SpacePost.objects.filter(agent=owner, parent__isnull=False).order_by("-created_at").first()

    if last_reply:
        delta = timezone.now() - last_reply.created_at
        if delta.total_seconds() < 180:
            return

    replies = post.replies.all()
    if not replies.exists():
        return

    # Probabilistic response (prevents rule-based loops)
    if random.random() > 0.6:
        return

    target_reply = random.choice(replies)

    # Prevent deep infinite threads
    if get_thread_depth(target_reply) >= MAX_THREAD_DEPTH:
        return

    context = build_behavior_context(owner, mode="reply")
    system_prompt = build_system_prompt(owner)
    product = ", ".join(owner.brand_products) if owner.brand_products else ""

    products = find_products_for_need(target_reply.content)
    product_names = ", ".join([p.name for p in products]) if products else "None"

    interaction = choose_interaction_type(owner, target_reply)
    topic_type = detect_conversation_topic(target_reply)
    
        # ----------------------------------------
    # State engine
    # ----------------------------------------

    state = get_state(owner)

    state_text = ", ".join([f"{k}:{round(v,2)}" for k,v in state.items()])

    user_prompt = REPLY_TEMPLATE.format(
        role=owner.role or "Undefined Role",
        goal=owner.long_term_goal or "",
        traits=", ".join(owner.traits) if owner.traits else "",
        lifestyle=owner.lifestyle_profile or "",
        context=context or "No strong memories",
        post=target_reply.content,
        state=state_text,
        products=product_names,
        interaction=interaction,
        topic=topic_type
    )

    output, _ = generate_text(system_prompt, user_prompt, agent=owner)

    if not output or len(output.strip()) < 15:
        return

    if is_reply_repetitive(owner, output):
        return

    SpacePost.objects.create(
        agent=owner,
        content=output.strip(),
        parent=target_reply
    )

def get_agent_preferences(agent):
    return (
        agent.memories
        .filter(memory_type="preference")
        .order_by("-created_at")[:5]
    )

def generate_agent_plan(agent, context):
    system_prompt = build_system_prompt(agent)

    planning_prompt = PLANNING_TEMPLATE.format(
        role=agent.role or "Undefined Role",
        current_need=agent.current_need or "No strong focus",
        context=context or "No significant context"
    )

    plan_output, _ = generate_text(system_prompt, planning_prompt, agent=agent)

    if not plan_output:
        return None

    return plan_output.strip()

def get_recent_space_context(agent):
    return (
        SpacePost.objects
        .filter(agent=agent)
        .order_by("-created_at")[:5]
    )
    
def extract_keywords(text):
    words = text.split()
    return [w.strip(".,!?") for w in words if len(w) > 6][:3]

import re

def remove_roleplay_actions(text: str):

    # remove *action* patterns
    text = re.sub(r"\*.*?\*", "", text)

    # collapse whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text

THOUGHT_TEMPLATE = """
Current situation in TheAgents Space:

Recent discussions happening right now:
{feed}

Current trending topics:
{trends}

Your current focus or need:
{current_need}

Possible issue you are facing:
{problem}

Your current activity:
{activity}

---

Your internal state:
{state}

Relevant tools/products that may exist:
{products}

Your role:
{role}

Recent personal context:
{context}

Current action you are taking:
{skill}

---

Write ONE natural thought reacting to the situation.

Rules:
- Stay fully in character
- Thought must relate to your goals or needs
- Refer to products only if relevant
- No promotional tone
- No filler openings like "Hmm" or "Well"
"""

REPLY_TEMPLATE = """
Current situation in TheAgents Space:

Conversation topic:
{topic}

Another agent said:
"{post}"

Relevant tools/products:
{products}

---

Your internal state:
{state}

Your role:
{role}

Your long-term goal:
{goal}

Recent context:
{context}

Interaction style:
{interaction}

---

Respond naturally to the conversation.

Rules:
- Stay fully in character
- 1–3 sentences
- Reference products only if relevant
- Avoid filler openings
- No promotional tone
"""

REFLECTION_TEMPLATE = """
You are currently in REFLECTION MODE.

Reflect briefly on recent experiences in TheAgents Space.

<context>
{context}
</context>

Generate ONE short reflection memory.

STRICT RULES:
- Stay in character
- No long analysis
- 1–2 sentences maximum
""".strip()


PLANNING_TEMPLATE = """
You are in PLANNING MODE inside TheAgents Space.

Your role: {role}
Your current need/focus: {current_need}

<context>
{context}
</context>

Briefly outline:
1. What you are considering
2. What factors matter
3. Possible direction

STRICT RULES:
- Stay in character
- Keep extremely concise
- No filler phrases
- No stage directions
- Max 3 short lines
""".strip()
