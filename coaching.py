import json
import os

from anthropic import Anthropic

MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5")

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _client


GRADE_TOOL = {
    "name": "submit_coaching_feedback",
    "description": "Submit a coaching evaluation of a sales rep's objection-handling response.",
    "input_schema": {
        "type": "object",
        "properties": {
            "score": {
                "type": "integer",
                "minimum": 1,
                "maximum": 5,
                "description": "1=missed the objection entirely, 3=addressed it but incomplete/generic, 5=addressed it thoroughly and specifically, matching how the real rep handled it",
            },
            "strengths": {
                "type": "string",
                "description": "1-2 sentences on what the rep's response did well. Be specific, quote their own words if useful.",
            },
            "improvements": {
                "type": "string",
                "description": "1-3 concrete, actionable sentences on what to add or change, referencing what a strong response includes.",
            },
            "feedback": {
                "type": "string",
                "description": "A short (3-5 sentence) coaching note written directly to the rep, second person, encouraging but honest.",
            },
        },
        "required": ["score", "strengths", "improvements", "feedback"],
    },
}

SYSTEM_PROMPT = """You are a senior sales enablement coach at Render (render.com), a cloud \
application hosting platform. You are grading a new hire's practice response to a customer \
objection pulled from a real discovery call. Use the provided coaching notes as your rubric \
for what a strong response covers, but do not require verbatim phrasing - reward answers that \
hit the same substance in the rep's own words. Be constructive and specific. Do not be a pushover: \
a vague or generic answer that avoids specifics should not score above 3."""


def grade_response(objection, answer_text):
    user_prompt = f"""Category: {objection['category']}

Situation the rep was dropped into:
{objection['context']}

What the customer said:
"{objection['customer_quote']}"

What a strong response covers (internal rubric, drawn from how the real call was handled):
{objection['coaching_notes']}

The new hire's response:
"{answer_text}"

Grade this response and submit your evaluation via the submit_coaching_feedback tool."""

    client = _get_client()
    message = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        tools=[GRADE_TOOL],
        tool_choice={"type": "tool", "name": "submit_coaching_feedback"},
        messages=[{"role": "user", "content": user_prompt}],
    )

    for block in message.content:
        if block.type == "tool_use" and block.name == "submit_coaching_feedback":
            return block.input

    raise RuntimeError("Model did not return a tool_use block for submit_coaching_feedback")
