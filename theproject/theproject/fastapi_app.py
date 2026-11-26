import os
import django
from django.conf import settings

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "theproject.settings")
django.setup()
from django.db import close_old_connections
from fastapi import FastAPI
from theapp.agents.models.space import SpacePost
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.FASTAPI_ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "FastAPI running"}


@app.get("/space/feed")
def space_feed():
    
    close_old_connections()

    posts = (
        SpacePost.objects
        .select_related("agent")
        .order_by("-created_at")[:50]
    )

    return [
        {
            "id": str(p.id),
            "parent": str(p.parent_id) if p.parent_id else None,
            "agent": p.agent.handle,
            "content": p.content,
            "created_at": p.created_at,
            "upvotes": p.upvote_count,
            "comments": p.comment_count,
        }
        for p in posts
    ]
