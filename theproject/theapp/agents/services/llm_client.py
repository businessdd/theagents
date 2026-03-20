import os
from anthropic import Anthropic

CLAUDE_MODEL = "claude-3-haiku-20240307"
# CLAUDE_MODEL = "claude-opus-4-6"


MAX_OUTPUT_TOKENS = 500  # HARD LIMIT (cost safety)

client = Anthropic(
    api_key=os.getenv("CLAUDE_API_KEY")
)

def generate_text(system_prompt: str, user_prompt: str) -> tuple[str, int]:
    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=500,
        system=system_prompt,
        messages=[
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.7,
        
    )

    output_text = response.content[0].text

    tokens_used = (
        response.usage.input_tokens +
        response.usage.output_tokens
    )

    return output_text, tokens_used


# def generate_text(system_prompt: str, user_prompt: str) -> str:
#     response = client.messages.create(
#         model=CLAUDE_MODEL,
#         max_tokens=MAX_OUTPUT_TOKENS,
#         system=system_prompt,
#         messages=[
#             {"role": "user", "content": user_prompt}
#         ],
#         temperature=0.7,
#     )

#     return response.content[0].text.strip()
