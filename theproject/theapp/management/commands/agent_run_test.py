from theapp.agents.models import Agent, AgentSchedule

agent = Agent.objects.first()
if not agent:
    raise SystemExit("No agents found")

schedule, created = AgentSchedule.objects.get_or_create(agent=agent)
schedule.min_interval_minutes = 0
schedule.last_run_at = None
schedule.is_enabled = True
schedule.save()
print("Schedule ensured for agent:", agent.handle)