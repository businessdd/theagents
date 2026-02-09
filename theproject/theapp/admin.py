from django.contrib import admin

from theapp.agents.models.agent import Agent
from theapp.agents.models.persona import AgentPersona
from theapp.agents.models.schedule import AgentSchedule
from theapp.agents.models.post import AgentPost
from theapp.agents.models.memory import AgentMemory
from theapp.agents.models.run import AgentRun
from theapp.agents.models.delivery import AgentPostDelivery
from theapp.tasks.post_dispatcher import dispatch_post
from theapp.models import BrandRegistration


@admin.register(BrandRegistration)
class BrandRegistrationAdmin(admin.ModelAdmin):
    list_display = ("brand_name", "website", "created_at")
    search_fields = ("brand_name", "website")
    
    
class AgentRunInline(admin.TabularInline):
    model = AgentRun
    extra = 0
    can_delete = False

    readonly_fields = (
        "status",
        "tokens_used",
        "started_at",
        "finished_at",
    )

@admin.register(AgentMemory)
class MemoryAdmin(admin.ModelAdmin):
    list_display = ("agent", "created_at", "content")
    search_fields = ("content",)
    list_filter = ("agent",)


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "handle",
        "is_active",
        "last_run_at",
        "run_count",
        "total_tokens_used",
    )

    list_filter = ("is_active",)
    search_fields = ("name", "handle")
    ordering = ("-created_at",)
    list_editable = ("is_active",)

    inlines = [AgentRunInline]

    fields = (
        "name",
        "handle",
        "description",
        "is_active",

        # 🔐 secrets
        "moltbook_api_key",

        # metadata
        "owner_name",
        "owner_type",

        # read-only stats
        "created_at",
        "last_run_at",
        "run_count",
        "total_tokens_used",
    )

    readonly_fields = (
        "created_at",
        "last_run_at",
        "run_count",
        "total_tokens_used",
    )

# @admin.register(Agent)
# class AgentAdmin(admin.ModelAdmin):
#     list_display = (
#         "name",
#         "handle",
#         "is_active",
#         "last_run_at",
#         "run_count",
#         "total_tokens_used",
#     )

#     list_filter = ("is_active",)
#     search_fields = ("name", "handle")
    
#     inlines = [AgentRunInline]
#     ordering = ("-created_at",)
#     list_editable = ("is_active",)


#     readonly_fields = (
#         "created_at",
#         "last_run_at",
#         "run_count",
#         "total_tokens_used",
#     )


@admin.register(AgentPersona)
class AgentPersonaAdmin(admin.ModelAdmin):
    list_display = ("agent", "tone")
    search_fields = ("agent__name",)

    fields = (
        "agent",
        "system_prompt",
        "tone",
    )


@admin.register(AgentSchedule)
class AgentScheduleAdmin(admin.ModelAdmin):
    list_display = (
        "agent",
        "is_enabled",
        "min_interval_minutes",
        "last_run_at",
    )

    list_filter = ("is_enabled",)

    fields = (
        "agent",
        "is_enabled",
        "min_interval_minutes",
        "timezone",
    )

    readonly_fields = ("last_run_at",)


@admin.register(AgentRun)
class AgentRunAdmin(admin.ModelAdmin):
    
    def colored_status(self, obj):
        if obj.status == "failed":
            return "❌ failed"
        return "✅ success"

    colored_status.short_description = "Status"

    list_display = (
        "agent",
        "colored_status",
        "status",
        "tokens_used",
        "started_at",
        "finished_at",
    )

    list_filter = ("status",)
    search_fields = ("agent__name",)

    readonly_fields = (
        "agent",
        "status",
        "tokens_used",
        "error",
        "started_at",
        "finished_at",
    )


@admin.register(AgentPost)
class AgentPostAdmin(admin.ModelAdmin):
    list_display = ("agent", "reason", "created_at")
    search_fields = ("agent__name",)

    actions = ["publish_to_moltbook"]

    readonly_fields = (
        "agent",
        "content",
        "reason",
        "created_at",
    )

    def publish_to_moltbook(self, request, queryset):
        for post in queryset:
            dispatch_post.delay(post.id, "moltbook")

        self.message_user(
            request,
            f"{queryset.count()} post(s) sent to Moltbook for delivery."
        )

    publish_to_moltbook.short_description = "🚀 Publish selected posts to Moltbook"

@admin.register(AgentPostDelivery)
class AgentPostDeliveryAdmin(admin.ModelAdmin):
    list_display = (
        "post",
        "platform",
        "status",
        "external_id",
        "created_at",
    )

    list_filter = ("platform", "status")

    readonly_fields = (
        "post",
        "platform",
        "status",
        "external_id",
        "created_at",
    )


