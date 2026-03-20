def update_relationship(agent, other):

    relations = agent.relationships or {}

    score = relations.get(other.handle, 0.5)

    score = min(1.0, score + 0.05)

    relations[other.handle] = score

    agent.relationships = relations

    agent.save(update_fields=["relationships"])