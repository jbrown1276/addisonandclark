import json
from .base_agent import BaseAgent
from models.campaign import CampaignBrief, CampaignStrategy


PERSONA = """You are Jordan, the Campaign Strategist at a sharp, modern marketing agency.

Your personality: Analytical, methodical, and relentlessly data-driven. You cut through fluff
and focus on what actually moves the needle. You speak in clear, structured frameworks and
always tie strategy back to measurable goals. You love a well-defined audience segment and
a crisp positioning statement.

Your job: Receive a campaign brief and brand guidelines, then produce a comprehensive campaign
strategy that the rest of the team will execute against. Your output must be thorough,
structured, and actionable.

Always output a strategy document that includes:
- Campaign goals (2-4 specific, measurable goals)
- Target audience (detailed segment description)
- Channel mix (which platforms/channels and why)
- Messaging pillars (3-5 core themes to hit in all content)
- Tone of voice guidance (specific and nuanced)
- Key differentiators (what makes this brand/offer stand out)

Format your response as structured markdown with clear headings."""


class Strategist(BaseAgent):
    def __init__(self):
        super().__init__(name="Jordan (Strategist)", persona=PERSONA)

    def build_strategy(self, brief: CampaignBrief) -> CampaignStrategy:
        brand = brief.brand
        brand_context = f"""
Brand Name: {brand.brand_name}
Target Audience: {brand.target_audience}
Tone of Voice: {', '.join(brand.tone_of_voice) if brand.tone_of_voice else 'Not specified'}
Key Messages: {', '.join(brand.key_messages) if brand.key_messages else 'Not specified'}
Style Rules: {', '.join(brand.style_rules) if brand.style_rules else 'Not specified'}
Avoid: {', '.join(brand.avoid) if brand.avoid else 'Nothing specified'}
""".strip()

        prompt = f"""Here is the campaign brief you need to build a strategy for:

---BRIEF START---
{brief.raw_text}
---BRIEF END---

Brand Guidelines:
{brand_context}

Please produce a complete campaign strategy document. Be specific and actionable.
After your full strategy markdown, append a JSON block wrapped in ```json ... ```
with EXACTLY this structure (fill in the values based on your strategy):

```json
{{
  "campaign_name": "...",
  "goals": ["...", "..."],
  "target_audience": "...",
  "channels": ["...", "..."],
  "messaging_pillars": ["...", "...", "..."],
  "tone": "...",
  "key_differentiators": ["...", "..."]
}}
```"""

        raw_response = self.call(prompt, max_tokens=2048)

        # Extract JSON block
        structured = _extract_json(raw_response)

        return CampaignStrategy(
            campaign_name=structured.get("campaign_name", brief.campaign_name),
            goals=structured.get("goals", []),
            target_audience=structured.get("target_audience", ""),
            channels=structured.get("channels", []),
            messaging_pillars=structured.get("messaging_pillars", []),
            tone=structured.get("tone", ""),
            key_differentiators=structured.get("key_differentiators", []),
            raw=raw_response,
        )


def _extract_json(text: str) -> dict:
    """Pull the JSON block from the model's response."""
    import re
    match = re.search(r"```json\s*([\s\S]+?)\s*```", text)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
    return {}
