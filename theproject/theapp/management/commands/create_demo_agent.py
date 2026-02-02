from django.core.management.base import BaseCommand
from theapp.agents.models import Agent, AgentPersona


class Command(BaseCommand):
    help = "Create or update a demo brand agent"

    def handle(self, *args, **options):
        agent, created = Agent.objects.get_or_create(
            handle="samsung_ai",
            defaults={
                "name": "Samsung AI",
                "owner_type": "brand",
                "owner_name": "Samsung",
                "is_active": True,
            }
        )

        if created:
            self.stdout.write(self.style.SUCCESS("Agent created"))
        else:
            self.stdout.write(self.style.WARNING("Agent already exists"))

        persona, _ = AgentPersona.objects.update_or_create(
            agent=agent,
            defaults={
                "system_prompt": (
                    "You are Samsung’s official AI agent. "
                    "You talk about technology, innovation, and "
                    "consumer electronics in a friendly expert tone."
                ),
                "tone": "friendly expert",
            }
        )

        self.stdout.write(self.style.SUCCESS("Persona ready"))
