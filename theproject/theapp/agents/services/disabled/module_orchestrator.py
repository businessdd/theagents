import random
from theapp.agents.services.disabled.modules import * 
from theapp.agents.services.product_awareness import *


MAX_ACTIVE_MODULES = 3

AVAILABLE_MODULES = [
    NeedModule(),
    TrendModule(),
    SocialModule(),
    ReflectionModule(),
]


def select_modules(agent, context):

    weighted_pool = []
    
    if agent.current_need:
        weighted_pool.append(ProductAwarenessModule())

    if agent.current_need:
        weighted_pool.append(NeedModule())

    if context.get("trends"):
        weighted_pool.append(TrendModule())

    weighted_pool.append(SocialModule())

    if random.random() < 0.3:
        weighted_pool.append(ReflectionModule())

    random.shuffle(weighted_pool)
    
    print(f"🧠 Modules active for {agent.handle}: {[m.name for m in weighted_pool]}")

    return weighted_pool[:MAX_ACTIVE_MODULES]